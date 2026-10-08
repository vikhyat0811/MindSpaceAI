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

@Composable fun DigitalTwinAnalysisScreen(repository:MindSpaceRepository,onBack:()->Unit,onComplete:()->Unit){
 var loading by remember{mutableStateOf(false)};var result by remember{mutableStateOf<com.mindspaceai.network.DigitalTwinState?>(null)};var error by remember{mutableStateOf<String?>(null)}
 ScreenScaffold("Digital Twin Analysis",onBack){
  CardBox{Text("Room Analysis",color=MindSpaceText,fontSize=18.sp);Spacer(Modifier.height(8.dp));Text("Prototype analysis reads the current backend Digital Twin. Camera/vision ingestion remains a later integration.",color=MindSpaceTextSecondary,fontSize=12.sp);Spacer(Modifier.height(14.dp));Text("✓ Device discovery contract",color=MindSpaceSuccess);Text("✓ State synchronization contract",color=MindSpaceSuccess);Text("○ Camera / room perception",color=MindSpaceWarning);Spacer(Modifier.height(12.dp));if(result!=null) Text("Detected ${result!!.environment.devices.size} devices",color=MindSpaceCyan);if(error!=null) Text(error!!,color=MindSpaceWarning)}
 Spacer(Modifier.height(14.dp));PrimaryButton("Analyze Current Twin",{loading=true;error=null; /* Launched below */},Modifier.fillMaxWidth(),!loading)
 LaunchedEffect(loading){if(loading){try{result=repository.getDigitalTwin();onComplete()}catch(e:Exception){error=e.message};loading=false}}
 }
}
