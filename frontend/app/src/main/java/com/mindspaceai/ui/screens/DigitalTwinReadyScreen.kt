package com.mindspaceai.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.repository.MindSpaceRepository
import com.mindspaceai.ui.components.*
import com.mindspaceai.ui.theme.*

@Composable fun DigitalTwinReadyScreen(repository:MindSpaceRepository,onBack:()->Unit,onProceed:()->Unit){
 var twin by remember{mutableStateOf<com.mindspaceai.network.DigitalTwinState?>(null)};LaunchedEffect(Unit){runCatching{repository.getDigitalTwin()}.onSuccess{twin=it}}
 ScreenScaffold("Digital Twin Ready",onBack){CardBox{Text("✓ Digital Twin Ready",color=MindSpaceSuccess,fontSize=20.sp);Spacer(Modifier.height(8.dp));Text("The backend environment is available for controlled actions.",color=MindSpaceTextSecondary,fontSize=12.sp);Spacer(Modifier.height(14.dp));Text("Devices: ${twin?.environment?.devices?.size ?: "…"}",color=MindSpaceText);Text("Visual room environment: prototype pending",color=MindSpaceWarning,fontSize=11.sp)};Spacer(Modifier.height(16.dp));PrimaryButton("Proceed to Control →",onProceed,Modifier.fillMaxWidth())}
}
