package com.mindspaceai.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.network.*
import com.mindspaceai.repository.MindSpaceRepository
import com.mindspaceai.ui.components.*
import com.mindspaceai.ui.theme.*

@Composable fun ActionSuggestionScreen(repository:MindSpaceRepository,twin:DigitalTwinState?,onBack:()->Unit,onConfirm:(DeviceState,String)->Unit,onCancel:()->Unit){
 var live by remember{mutableStateOf(twin)};LaunchedEffect(Unit){runCatching{repository.getDigitalTwin()}.onSuccess{live=it}}
 val device=live?.environment?.devices?.firstOrNull();val action=if(device?.state=="ON")"TURN_OFF" else "TURN_ON"
 ScreenScaffold("Action Suggestion",onBack){
  CardBox{Text("Intent → Action",color=MindSpaceText,fontSize=18.sp);Spacer(Modifier.height(8.dp));Text("Agentic AI: pending implementation",color=MindSpaceWarning,fontSize=12.sp);Text("Current prototype uses explicit user confirmation before Digital Twin execution.",color=MindSpaceTextSecondary,fontSize=12.sp)}
  Spacer(Modifier.height(12.dp));CardBox{Text("Suggested device",color=MindSpaceTextSecondary,fontSize=12.sp);Text(device?.name ?: "No device loaded",color=MindSpaceText,fontSize=20.sp);Spacer(Modifier.height(5.dp));Text("Current state: ${device?.state ?: "—"}",color=MindSpaceCyan);Text("Suggested action: $action",color=MindSpaceText)}
  Spacer(Modifier.height(16.dp));PrimaryButton("Confirm & Execute",{if(device!=null)onConfirm(device,action)},Modifier.fillMaxWidth(),device!=null);TextButton(onClick=onCancel,Modifier.fillMaxWidth()){Text("Cancel")}
 }
}
