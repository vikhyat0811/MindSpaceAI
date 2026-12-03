package com.mindspaceai.ui.screens

import android.content.Context
import android.net.Uri
import android.provider.OpenableColumns
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.network.EEGUploadResponse
import com.mindspaceai.repository.MindSpaceRepository
import com.mindspaceai.ui.components.*
import com.mindspaceai.ui.theme.*
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.ByteArrayOutputStream

private fun orderedPredictionTimeline(predictions: List<com.mindspaceai.network.EEGWindowPrediction>): String {
    if (predictions.isEmpty()) return "No complete model-sized windows were produced."
    val runs = mutableListOf<Pair<String, IntRange>>()
    var runLabel = predictions.first().prediction
    var runStart = 0
    predictions.forEachIndexed { index, item ->
        if (item.prediction != runLabel) {
            runs += runLabel to (runStart..index - 1)
            runLabel = item.prediction
            runStart = index
        }
    }
    runs += runLabel to (runStart..predictions.lastIndex)
    return runs.joinToString(" → ") { (label, range) ->
        val firstWindow = predictions[range.first].windowIndex + 1
        val lastWindow = predictions[range.last].windowIndex + 1
        "$label × ${range.count()} (windows $firstWindow–$lastWindow)"
    }
}


private const val MAX_RECORDING_BYTES = 64 * 1024 * 1024

private fun selectedFileName(context: Context, uri: Uri): String {
    context.contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)?.use { cursor ->
        if (cursor.moveToFirst()) {
            val index = cursor.getColumnIndex(OpenableColumns.DISPLAY_NAME)
            if (index >= 0) return cursor.getString(index)
        }
    }
    return uri.lastPathSegment?.substringAfterLast('/') ?: "recording"
}

private fun readRecording(context: Context, uri: Uri): ByteArray {
    val input = context.contentResolver.openInputStream(uri)
        ?: throw IllegalArgumentException("Could not open the selected recording.")
    input.use { stream ->
        val output = ByteArrayOutputStream()
        val buffer = ByteArray(16 * 1024)
        var total = 0
        while (true) {
            val count = stream.read(buffer)
            if (count < 0) break
            total += count
            require(total <= MAX_RECORDING_BYTES) { "Recording exceeds the 64 MiB upload limit." }
            output.write(buffer, 0, count)
        }
        return output.toByteArray()
    }
}


@Composable
fun EEGScreen(repository: MindSpaceRepository, onBack: () -> Unit, onReviewIntent: () -> Unit) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var fileName by remember { mutableStateOf<String?>(null) }
    var message by remember { mutableStateOf("Select an EEG recording to upload") }
    var busy by remember { mutableStateOf(false) }
    var confirmingMappedAction by remember { mutableStateOf(false) }
    var result by remember { mutableStateOf<EEGUploadResponse?>(null) }

    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) {
            scope.launch {
                busy = true
                result = null
                fileName = selectedFileName(context, uri)
                message = "Reading recording…"
                try {
                    val bytes = withContext(Dispatchers.IO) { readRecording(context, uri) }
                    message = "Uploading and processing recording…"
                    result = repository.uploadEegRecording(fileName!!, bytes)
                    val latest = result!!.intentEvents.lastOrNull()
                    message = when {
                        latest == null -> "Recording processed. No stable intent was emitted; a stable event needs at least 1,500 samples."
                        latest.intent == "NO INTENT" -> "Recording processed. The temporal engine cleared the current intent."
                        else -> "Stable ${latest.intent} intent detected and saved."
                    }
                } catch (exception: Exception) {
                    message = exception.message ?: "Unable to process the selected recording."
                } finally {
                    busy = false
                }
            }
        }
    }

    ScreenScaffold("EEG & Intent", onBack) {
        CardBox {
            Eyebrow("Recording input")
            Spacer(Modifier.height(6.dp))
            Text("Analyze an EEG recording", color = MindSpaceText, fontSize = 19.sp, fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold)
            Spacer(Modifier.height(6.dp))
            Text("Choose EDF, BDF, or numeric CSV. The backend validates channel layout and the required 250 Hz sample rate.", color = MindSpaceTextSecondary, fontSize = 12.sp, lineHeight = 19.sp)
            Spacer(Modifier.height(12.dp))
            Button(enabled = !busy, onClick = { picker.launch(arrayOf("*/*")) }) {
                Text(if (busy) "Processing…" else "Choose EEG recording")
            }
            fileName?.let {
                Spacer(Modifier.height(8.dp))
                Text("Selected file", color = MindSpaceTextSecondary, fontSize = 10.sp, fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold)
                Text(it, color = MindSpacePrimary, fontSize = 12.sp, lineHeight = 17.sp)
            }
        }
        Spacer(Modifier.height(12.dp))
        CardBox {
            Eyebrow("Analysis")
            Spacer(Modifier.height(5.dp))
            Text("Inference and temporal intent", color = MindSpaceText, fontSize = 17.sp, fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold)
            Spacer(Modifier.height(8.dp))
            Text(message, color = if (result != null) MindSpaceText else MindSpaceTextSecondary, fontSize = 12.sp, lineHeight = 18.sp)
            result?.let { uploaded ->
                val pendingSequenceActionId = uploaded.workflowResult.actionId
                Spacer(Modifier.height(12.dp))
                Text("First window: ${uploaded.prediction}  •  confidence ${(uploaded.confidence * 100).toInt()}%", color = MindSpaceText)
                Text("${uploaded.sampleCount} samples • ${uploaded.windowPredictions.size} overlapping windows • ${uploaded.intentEvents.size} stable events saved", color = MindSpaceTextSecondary, fontSize = 12.sp)
                Spacer(Modifier.height(8.dp))
                Text("Intent transition sequence", color = MindSpaceText, fontSize = 14.sp)
                Text(uploaded.intentSequence.joinToString(" → ").ifEmpty { "No complete windows yet" }, color = MindSpaceCyan, fontSize = 16.sp)
                Text("Each output is the dominant model label in one chronological 6-second block. Repeated labels in adjacent blocks are retained. Stable events used for action review are separate.", color = MindSpaceTextSecondary, fontSize = 11.sp)
                Spacer(Modifier.height(6.dp))
                Text("Per-window predictions", color = MindSpaceText, fontSize = 14.sp)
                Text(orderedPredictionTimeline(uploaded.windowPredictions), color = MindSpacePrimary, fontSize = 13.sp, lineHeight = 19.sp)
                Text("Arrow order is chronological. Each prediction comes from a 4-second window stepped every 2 seconds; LEFT → RIGHT differs from RIGHT → LEFT. These are successive windows, not simultaneous intents.", color = MindSpaceTextSecondary, fontSize = 11.sp)
                Spacer(Modifier.height(8.dp))
                Text("Stable intent events (used for action review)", color = MindSpaceText, fontSize = 13.sp)
                uploaded.intentEvents.lastOrNull()?.let { event ->
                    Spacer(Modifier.height(6.dp))
                    Text("Latest intent: ${event.intent} (${event.eventType})", color = MindSpaceCyan, fontSize = 13.sp)
                }
                Spacer(Modifier.height(8.dp))
                Text("Device and task workflow", color = MindSpaceText, fontSize = 14.sp)
                Text(uploaded.workflowResult.message, color = MindSpaceTextSecondary, fontSize = 12.sp)
                if (uploaded.workflowResult.status == "ACTION_PENDING_CONFIRMATION" && pendingSequenceActionId != null) {
                    Spacer(Modifier.height(8.dp))
                    OutlinedButton(
                        enabled = !confirmingMappedAction,
                        onClick = {
                            scope.launch {
                                confirmingMappedAction = true
                                try {
                                    val execution = repository.confirmSequenceAction(pendingSequenceActionId)
                                    message = execution.message
                                } catch (exception: Exception) {
                                    message = exception.message ?: "Unable to execute the mapped task."
                                } finally {
                                    confirmingMappedAction = false
                                }
                            }
                        },
                    ) { Text(if (confirmingMappedAction) "Executing…" else "Confirm mapped task") }
                }
                if (uploaded.intentEvents.lastOrNull()?.let { it.intent != "NO INTENT" && it.eventId != null } == true) {
                    Spacer(Modifier.height(10.dp))
                    OutlinedButton(onClick = onReviewIntent) { Text("Review intent and action") }
                }
            }
            if (busy) {
                Spacer(Modifier.height(12.dp))
                LinearProgressIndicator(Modifier.fillMaxWidth(), color = MindSpaceCyan)
            }
        }
        Spacer(Modifier.height(12.dp))
        CardBox {
            Text("Recording format", color = MindSpaceText, fontSize = 16.sp)
            Spacer(Modifier.height(6.dp))
            Text("EDF/BDF must contain all 20 model channels at 250 Hz. CSV must be a numeric matrix with 20 channels in rows or columns, in the model channel order and expected signal units. Files are limited to 64 MiB.", color = MindSpaceTextSecondary, fontSize = 12.sp)
        }
    }
}
