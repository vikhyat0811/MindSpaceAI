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
import org.json.JSONObject
import retrofit2.HttpException
import java.io.ByteArrayOutputStream

private fun eegUploadErrorMessage(exception: Exception): String {
    val httpException = exception as? HttpException
        ?: return exception.message ?: "Unable to process the selected recording."
    val responseBody = runCatching {
        httpException.response()?.errorBody()?.string()
    }.getOrNull()
    val detail = runCatching {
        val value = JSONObject(responseBody.orEmpty()).opt("detail")
        when (value) {
            is String -> value
            null -> null
            else -> value.toString()
        }
    }.getOrNull()?.takeIf { it.isNotBlank() }
    return detail ?: httpException.message()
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
fun EEGScreen(repository: MindSpaceRepository, onBack: () -> Unit) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var fileName by remember { mutableStateOf<String?>(null) }
    var message by remember { mutableStateOf("Select an EEG recording to upload") }
    var busy by remember { mutableStateOf(false) }
    var confirmingMappedAction by remember { mutableStateOf(false) }
    var confirmedActionId by remember { mutableStateOf<String?>(null) }
    var confirmationMessage by remember { mutableStateOf<String?>(null) }
    var result by remember { mutableStateOf<EEGUploadResponse?>(null) }

    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) {
            scope.launch {
                busy = true
                result = null
                confirmedActionId = null
                confirmationMessage = null
                fileName = selectedFileName(context, uri)
                message = "Reading recording…"
                try {
                    val bytes = withContext(Dispatchers.IO) { readRecording(context, uri) }
                    message = "Uploading and processing recording…"
                    result = repository.uploadEegRecording(fileName!!, bytes)
                    message = "Recording analyzed."
                } catch (exception: Exception) {
                    message = eegUploadErrorMessage(exception)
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
            Eyebrow("Result")
            Spacer(Modifier.height(8.dp))
            if (result == null) {
                Text(message, color = MindSpaceTextSecondary, fontSize = 12.sp, lineHeight = 18.sp)
            }
            result?.let { uploaded ->
                val pendingSequenceActionId = uploaded.workflowResult.actionId
                Spacer(Modifier.height(10.dp))
                if (uploaded.intentSequence.isEmpty()) {
                    Text("No intent caught", color = MindSpaceWarning, fontSize = 18.sp, fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold)
                } else {
                    val label = uploaded.intentSequence.joinToString(" → ")
                    Text(
                        if (uploaded.intentSequence.size == 1) "Intention caught: $label" else "Intention sequence caught: $label",
                        color = MindSpaceCyan,
                        fontSize = 20.sp,
                        fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold,
                    )
                }

                Spacer(Modifier.height(8.dp))
                when (uploaded.workflowResult.status) {
                    "DEVICE_SELECTED" -> Text(
                        "${uploaded.workflowResult.deviceName ?: "Device"} selected. Upload another EEG recording to control it.",
                        color = MindSpaceTextSecondary,
                        fontSize = 13.sp,
                    )
                    "DEVICE_DESELECTED" -> Text(
                        "${uploaded.workflowResult.deviceName ?: "Device"} removed from the active selection.",
                        color = MindSpaceTextSecondary,
                        fontSize = 13.sp,
                    )
                    "ACTION_PENDING_CONFIRMATION" -> {
                        val actionLabel = when (uploaded.workflowResult.actionType) {
                            "TURN_ON" -> "Turn on"
                            "TURN_OFF" -> "Turn off"
                            "SET_SPEED" -> "Set speed to ${uploaded.workflowResult.actionValue ?: "the mapped level"}"
                            else -> uploaded.workflowResult.actionType?.replace('_', ' ') ?: "Run mapped task"
                        }
                        Text(
                            "${uploaded.workflowResult.deviceName ?: "Selected device"}: $actionLabel",
                            color = MindSpaceText,
                            fontSize = 15.sp,
                            fontWeight = androidx.compose.ui.text.font.FontWeight.Medium,
                        )
                        if (confirmationMessage != null) {
                            Text(confirmationMessage!!, color = MindSpaceCyan, fontSize = 13.sp)
                        } else {
                            Text("Confirm to apply this task to the virtual room.", color = MindSpaceTextSecondary, fontSize = 12.sp)
                        }
                    }
                    "CLARIFY" -> Text(
                        if (uploaded.workflowResult.message.contains("not mapped to select a device", ignoreCase = true)) {
                            "No device selected. Use a sequence mapped to select a device first."
                        } else uploaded.workflowResult.message,
                        color = MindSpaceTextSecondary,
                        fontSize = 13.sp,
                    )
                    "NO_ACTION", "REJECT" -> Text(
                        uploaded.workflowResult.message,
                        color = MindSpaceTextSecondary,
                        fontSize = 13.sp,
                    )
                    else -> Unit
                }

                if (uploaded.workflowResult.status == "ACTION_PENDING_CONFIRMATION" &&
                    pendingSequenceActionId != null && confirmedActionId != pendingSequenceActionId
                ) {
                    Spacer(Modifier.height(8.dp))
                    OutlinedButton(
                        enabled = !confirmingMappedAction,
                        onClick = {
                            scope.launch {
                                confirmingMappedAction = true
                                try {
                                    val execution = repository.confirmSequenceAction(pendingSequenceActionId)
                                    confirmationMessage = execution.message
                                    confirmedActionId = pendingSequenceActionId
                                } catch (exception: Exception) {
                                    confirmationMessage = exception.message ?: "Unable to execute the mapped task."
                                } finally {
                                    confirmingMappedAction = false
                                }
                            }
                        },
                    ) { Text(if (confirmingMappedAction) "Executing…" else "Confirm mapped task") }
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
