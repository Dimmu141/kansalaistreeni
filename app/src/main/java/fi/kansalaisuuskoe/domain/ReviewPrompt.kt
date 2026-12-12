package fi.kansalaisuuskoe.domain

/**
 * When to ask Google Play to show its rating card: at the end of a good practice session by a learner who has
 * come back on several days, and at most once every 60 days. Play applies its own quota too, so a request may
 * show nothing. There is no question before it ("Do you like the app?"), as Play's policy requires.
 */
object ReviewPrompt {
    const val MIN_QUESTIONS = 5
    const val MIN_ACCURACY = 0.7
    const val MIN_PRACTICE_DAYS = 3
    const val INTERVAL_MILLIS = 60L * 24 * 60 * 60 * 1000

    fun shouldAsk(correct: Int, total: Int, practiceDays: Int, lastAskedAt: Long?, now: Long): Boolean =
        total >= MIN_QUESTIONS && correct >= MIN_ACCURACY * total && practiceDays >= MIN_PRACTICE_DAYS &&
            (lastAskedAt == null || now - lastAskedAt >= INTERVAL_MILLIS)
}
