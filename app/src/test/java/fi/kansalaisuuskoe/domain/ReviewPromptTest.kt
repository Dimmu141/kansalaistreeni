package fi.kansalaisuuskoe.domain

import org.junit.Assert.*
import org.junit.Test

class ReviewPromptTest {
    private val now = 1_800_000_000_000L
    private val day = 24L * 60 * 60 * 1000

    @Test fun asksAfterGoodSessionByReturningLearner() {
        assertTrue(ReviewPrompt.shouldAsk(correct = 8, total = 10, practiceDays = 3, lastAskedAt = null, now = now))
        assertTrue(ReviewPrompt.shouldAsk(correct = 7, total = 10, practiceDays = 3, lastAskedAt = null, now = now))
    }

    @Test fun doesNotAskAfterShortOrWeakSessionsOrNewLearners() {
        assertFalse(ReviewPrompt.shouldAsk(correct = 4, total = 4, practiceDays = 5, lastAskedAt = null, now = now))
        assertFalse(ReviewPrompt.shouldAsk(correct = 6, total = 10, practiceDays = 5, lastAskedAt = null, now = now))
        assertFalse(ReviewPrompt.shouldAsk(correct = 10, total = 10, practiceDays = 2, lastAskedAt = null, now = now))
    }

    @Test fun waitsSixtyDaysBetweenRequests() {
        assertFalse(ReviewPrompt.shouldAsk(10, 10, 5, lastAskedAt = now - 59 * day, now = now))
        assertTrue(ReviewPrompt.shouldAsk(10, 10, 5, lastAskedAt = now - 60 * day, now = now))
    }

    @Test fun clockMovedBackDoesNotAsk() {
        assertFalse(ReviewPrompt.shouldAsk(10, 10, 5, lastAskedAt = now + day, now = now))
    }
}
