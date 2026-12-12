package fi.kansalaisuuskoe.ui

import android.app.Activity
import androidx.activity.compose.LocalActivity
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import com.google.android.gms.tasks.Task
import com.google.android.play.core.review.ReviewManagerFactory
import kotlinx.coroutines.delay
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlin.coroutines.resume
import kotlin.coroutines.resumeWithException

/**
 * Asks Google Play for its rating card once per finished session, if [eligible] was true when the results first
 * opened. The time is recorded before the request, because Play does not say whether the card was shown.
 * Outside a Play install (emulator, sideload) the request fails or shows nothing, which is ignored.
 * LocalActivity is used because InterfaceLocale replaces LocalContext with a non-Activity context.
 */
@Composable
internal fun PlayReviewRequest(sessionKey: String, eligible: Boolean, onRequested: (Long) -> Unit) {
    val activity = LocalActivity.current ?: return
    val ask = remember(sessionKey) { eligible }
    var requested by rememberSaveable(sessionKey) { mutableStateOf(false) }
    val record by rememberUpdatedState(onRequested)
    LaunchedEffect(sessionKey) {
        if (!ask || requested) return@LaunchedEffect
        delay(1500) // Let the results and celebration show first.
        requested = true
        record(System.currentTimeMillis())
        runCatching { showRatingCard(activity) }
    }
}

private suspend fun showRatingCard(activity: Activity) {
    val manager = ReviewManagerFactory.create(activity)
    val info = manager.requestReviewFlow().await()
    manager.launchReviewFlow(activity, info).await()
}

private suspend fun <T> Task<T>.await(): T = suspendCancellableCoroutine { continuation ->
    addOnCompleteListener { task ->
        if (task.isSuccessful) continuation.resume(task.result)
        else continuation.resumeWithException(task.exception ?: IllegalStateException("Play review request failed"))
    }
}
