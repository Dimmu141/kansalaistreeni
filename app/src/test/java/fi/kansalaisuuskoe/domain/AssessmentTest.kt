package fi.kansalaisuuskoe.domain

import kotlin.random.Random
import org.junit.Assert.*
import org.junit.Test

class AssessmentTest {
    private val q = Question("q", 1, "one", "Question?", listOf(AnswerOption("yes", "Yes"), AnswerOption("no", "No")),
        "yes", "Explanation", null, emptyList(), Source("Source", "https://example.org"), "fi", Difficulty.EASY, emptyList(), ContentStatus.DEMO)
    private val topics = listOf(Topic("one", "One", "First", 0), Topic("two", "Two", "Second", 1))
    private val questions = listOf(q, q.copy(id = "second", topicId = "two"), q.copy(id = "third", topicId = "two"))
    private fun session() = AssessmentSession("s", "fi", 1000, null, topics, questions, emptyMap(), 0)
    private fun finished() = Assessments.finish(session().copy(answers = mapOf("q" to "yes", "second" to "no", "third" to "yes")), 2000)

    @Test fun `queue balances topics before taking more from a large topic`() {
        val pool = (0..25).map { q.copy(id = "large-$it") } + q.copy(id = "small", topicId = "two")
        val queue = Assessments.queue(pool, "fi", Random(123))
        assertEquals(20, queue.size)
        assertEquals(setOf("one", "two"), queue.take(2).map { it.topicId }.toSet())
        assertEquals(queue.size, queue.map { it.id }.distinct().size)
        assertEquals(queue, Assessments.queue(pool, "fi", Random(123)))
    }
    @Test fun `queue samples both formats at the configured share`() {
        val statement = q.copy(format = QuestionFormat.TRUE_FALSE)
        val pool = (0..29).map { q.copy(id = "choice-$it", topicId = if (it % 2 == 0) "one" else "two") } +
            (0..29).map { statement.copy(id = "statement-$it", topicId = if (it % 2 == 0) "one" else "two") }
        val queue = Assessments.queue(pool, "fi", Random(7), ExamProfile("mixed", questionCount = 20, trueFalseShare = 0.3))
        assertEquals(20, queue.size)
        assertEquals(6, queue.count { it.format == QuestionFormat.TRUE_FALSE })
        assertEquals(queue.size, queue.map { it.id }.distinct().size)
        val half = Assessments.queue(pool, "fi", Random(7), ExamProfile("test", questionCount = 10, trueFalseShare = 0.5))
        assertEquals(5 to 5, half.count { it.format == QuestionFormat.TRUE_FALSE } to half.count { it.format == QuestionFormat.SINGLE_CHOICE })
    }
    @Test fun `a missing format is filled from the other without shortening`() {
        val statements = (0..29).map { q.copy(id = "statement-$it", format = QuestionFormat.TRUE_FALSE) }
        assertEquals(20, Assessments.queue(statements, "fi", Random(3)).size)
        val fewStatements = (0..29).map { q.copy(id = "choice-$it") } + statements.take(2)
        val queue = Assessments.queue(fewStatements, "fi", Random(3), ExamProfile("mixed", questionCount = 20, trueFalseShare = 0.3))
        assertEquals(20, queue.size)
        assertEquals(2, queue.count { it.format == QuestionFormat.TRUE_FALSE })
    }
    @Test fun `the default assessment is multiple choice only, like the official test`() {
        val statement = q.copy(format = QuestionFormat.TRUE_FALSE)
        val pool = (0..29).map { q.copy(id = "choice-$it") } + (0..29).map { statement.copy(id = "statement-$it") }
        val queue = Assessments.queue(pool, "fi", Random(11), count = 30)
        assertEquals(30, queue.size)
        assertEquals(0, queue.count { it.format == QuestionFormat.TRUE_FALSE })
    }
    @Test fun `queue uses only requested language and handles empty and small material`() {
        val mixed = questions + q.copy(id = "swedish", language = "sv")
        assertEquals(3, Assessments.queue(mixed, "fi", Random(1)).size)
        assertEquals(listOf("swedish"), Assessments.queue(mixed, "sv").map { it.id })
        assertTrue(Assessments.queue(emptyList(), "fi").isEmpty())
    }
    @Test fun `answer can be changed without modifying the input session`() {
        val initial = session()
        val selected = Assessments.select(initial, "q", "no")
        val changed = Assessments.select(selected, "q", "yes")
        assertTrue(initial.answers.isEmpty())
        assertEquals(1, changed.answeredCount)
        assertEquals("yes", changed.answers["q"])
    }
    @Test(expected = IllegalArgumentException::class) fun `unknown option cannot be selected`() { Assessments.select(session(), "q", "invalid") }
    @Test(expected = IllegalArgumentException::class) fun `unanswered assessment cannot finish`() { Assessments.finish(session(), 2000) }
    @Test(expected = IllegalStateException::class) fun `results cannot be obtained before finishing`() { Assessments.result(session()) }
    @Test fun `results derive accuracy and topic counts from final choices`() {
        val result = Assessments.result(finished())
        assertEquals(2, result.correct); assertEquals(3, result.total); assertEquals(66, result.accuracy)
        assertEquals(listOf(1, 1), result.topics.map { it.correct })
        assertEquals(listOf(1, 2), result.topics.map { it.total })
        assertEquals(listOf("second"), result.mistakes.map { it.id })
    }
    @Test fun `finishing twice retains original result and timestamp`() {
        val session = finished()
        assertEquals(session, Assessments.finish(session, 9000))
    }
    @Test(expected = IllegalStateException::class) fun `finished choices are immutable`() { Assessments.select(finished(), "q", "no") }
    @Test fun `position can move in either direction`() {
        assertEquals(0, Assessments.move(Assessments.move(session(), 2), 0).position)
    }
    @Test(expected = IllegalArgumentException::class) fun `invalid position is rejected`() { Assessments.move(session(), 3) }
    @Test fun `queue honours a chosen length`() {
        val pool = (0..49).map { q.copy(id = "q$it", topicId = if (it % 2 == 0) "one" else "two") }
        assertEquals(40, Assessments.queue(pool, "fi", Random(5), count = 40).size)
        assertEquals(30, Assessments.queue(pool, "fi", Random(5), count = 30).map { it.id }.distinct().size)
        assertTrue(Assessments.MAX_QUESTIONS >= Assessments.LENGTHS.max())
    }
    @Test fun `untimed session never expires`() {
        assertNull(session().deadline)
        assertFalse(session().expired(Long.MAX_VALUE))
    }
    @Test fun `timed session ends at its deadline and finishes with unanswered questions counted wrong`() {
        val timed = session().copy(timeLimitMinutes = 3, answers = mapOf("q" to "yes"))
        assertEquals(1000 + 180_000L, timed.deadline)
        assertFalse(timed.expired(180_999)); assertTrue(timed.expired(181_000))
        val result = Assessments.result(Assessments.finish(timed, 181_000))
        assertEquals(1 to 3, result.correct to result.total)
        assertEquals(2, result.unanswered)
        assertEquals(listOf("second", "third"), result.mistakes.map { it.id })
    }
    @Test(expected = IllegalArgumentException::class) fun `timed session cannot finish unanswered before its deadline`() {
        Assessments.finish(session().copy(timeLimitMinutes = 3), 2000)
    }
    @Test(expected = IllegalStateException::class) fun `answers are refused after the deadline`() {
        Assessments.select(session().copy(timeLimitMinutes = 1), "q", "yes", now = 61_000)
    }
    @Test fun `follow up excludes removed revised and silently changed facts`() {
        val old = finished()
        assertTrue(Assessments.practiceMistakes(old, listOf(q)).isEmpty())
        assertTrue(Assessments.practiceMistakes(old, questions.map { it.copy(revision = 2) }).isEmpty())
        assertTrue(Assessments.practiceMistakes(old, questions.map { it.copy(text = "Changed?") }).isEmpty())
        assertEquals(listOf("second"), Assessments.practiceMistakes(old, questions).map { it.id })
    }
    @Test fun `supporting explanation update keeps native follow up eligible and uses current content`() {
        val updated = questions.map { it.copy(explanation = "New explanation", translations = mapOf("en" to QuestionTranslation("Question?", q.options, "English"))) }
        assertEquals(listOf(updated[1]), Assessments.practiceMistakes(finished(), updated))
        assertEquals("Explanation", finished().questions[1].explanation)
    }
}
