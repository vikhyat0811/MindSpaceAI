package com.mindspaceai.ui.screens

import android.content.Intent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.repository.MindSpaceRepository
import com.mindspaceai.ui.components.*
import com.mindspaceai.ui.theme.*

@Composable fun EEGScreen(repository: MindSpaceRepository,onBack:()->Unit) {
    var fileName by remember { mutableStateOf<String?>(null) }; var message by remember { mutableStateOf("No EEG window submitted") }; var busy by remember { mutableStateOf(false) }
    val picker=rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()){ uri -> if(uri!=null) fileName=uri.lastPathSegment ?: "EEG file selected" }
    ScreenScaffold("EEG & Intent",onBack){
        CardBox { Text("EEGNeX LEFT / RIGHT",color=MindSpaceText,fontSize=18.sp);Spacer(Modifier.height(6.dp));Text("Backend contract: exactly 20 channels × 1000 samples at 250 Hz.",color=MindSpaceTextSecondary,fontSize=12.sp);Spacer(Modifier.height(12.dp));StatusPill("EEG API connected when backend is online") }
        Spacer(Modifier.height(12.dp));
        CardBox { Text("EDF / EEG file",color=MindSpaceText,fontSize=16.sp);Spacer(Modifier.height(6.dp));Text(fileName ?: "No file selected",color=MindSpaceTextSecondary);Spacer(Modifier.height(12.dp));Button(onClick={picker.launch(arrayOf("*/*"))}){Text("Choose EEG file")};Spacer(Modifier.height(8.dp));Text("Prototype note: the current FastAPI EEG endpoint accepts a numeric 20×1000 window, not an EDF upload. File-to-window extraction will be connected when the ingestion layer is finalized.",color=MindSpaceWarning,fontSize=11.sp,lineHeight=16.sp)}
        Spacer(Modifier.height(12.dp));
        CardBox { Text("Temporal Engine",color=MindSpaceText,fontSize=16.sp);Spacer(Modifier.height(6.dp));Text("Continuous input uses 1000-sample windows with 250-sample step. Software state is NO INTENT / LEFT / RIGHT.",color=MindSpaceTextSecondary,fontSize=12.sp);Spacer(Modifier.height(10.dp));Button(enabled=!busy,onClick={message="Ready for real EEG window"}){Text("Prepare Intent Session")};Spacer(Modifier.height(8.dp));Text(message,color=MindSpaceCyan,fontSize=12.sp)}
    }
}
