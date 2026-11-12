package fi.kansalaisuuskoe

import android.app.Activity
import android.app.Instrumentation
import android.content.Intent
import android.content.IntentFilter
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.v2.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import fi.kansalaisuuskoe.data.*
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/** Without a feedback form, Settings → About still offers feedback by email to the support address. */
@RunWith(AndroidJUnit4::class)
class FeedbackLinkTest {
    @get:Rule val rule = createAndroidComposeRule<MainActivity>()
    private val app get() = rule.activity.application as CitizenshipApplication

    @Before fun reset(): Unit = runBlocking {
        app.container.database.clearAllTables(); app.container.learning.initialize(app)
        app.container.settings.setInterfaceLanguage(InterfaceLanguage.ENGLISH)
    }

    @Test fun feedbackOpensAnEmailToTheSupportAddress() {
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val filter = IntentFilter(Intent.ACTION_SENDTO).apply { addDataScheme("mailto") }
        val monitor = instrumentation.addMonitor(filter, Instrumentation.ActivityResult(Activity.RESULT_OK, null), true)
        try {
            rule.waitUntil(15_000) { rule.onAllNodesWithContentDescription("Settings").fetchSemanticsNodes().isNotEmpty() }
            rule.onNodeWithContentDescription("Settings").performClick()
            rule.onNode(hasScrollAction()).performScrollToNode(hasText("Send feedback"))
            rule.onNodeWithText("Send feedback").assertIsDisplayed().performClick()
            rule.waitUntil(5_000) { monitor.hits > 0 }
            val sent = monitor.lastActivity?.intent
            assertEquals(1, monitor.hits)
            if (sent != null) {
                assertArrayEquals(arrayOf("dmitry.gurbanov@protonmail.com"), sent.getStringArrayExtra(Intent.EXTRA_EMAIL))
                assertEquals("Kansalaistreeni ${BuildConfig.VERSION_NAME}", sent.getStringExtra(Intent.EXTRA_SUBJECT))
            }
        } finally {
            instrumentation.removeMonitor(monitor)
        }
    }
}
