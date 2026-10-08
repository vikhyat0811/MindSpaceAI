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

@Composable fun DigitalTwinScreen(repository:MindSpaceRepository,onBack:()->Unit,onAnalysis:()->Unit){
 var twin by remember{mutableStateOf<com.mindspaceai.network.DigitalTwinState?>(null)};var error by remember{mutableStateOf<String?>(null)}
 LaunchedEffect(Unit){try{twin=repository.getDigitalTwin()}catch(e:Exception){error=e.message}}
 ScreenScaffold("Digital Twin",onBack){
  CardBox{Text("Room Digital Twin",color=MindSpaceText,fontSize=18.sp);Spacer(Modifier.height(6.dp));Text("Backend-managed structured environment and device state.",color=MindSpaceTextSecondary,fontSize=12.sp);Spacer(Modifier.height(10.dp));StatusPill(if(twin!=null) "Twin loaded" else if(error!=null) "Backend error" else "Loading…",twin!=null)}
  Spacer(Modifier.height(12.dp));
  if(twin!=null) CardBox{Text(twin!!.environment.name,color=MindSpaceText,fontSize=16.sp);Text("Environment: ${twin!!.environment.environmentId}  •  Version ${twin!!.version}",color=MindSpaceTextSecondary,fontSize=11.sp);Spacer(Modifier.height(12.dp));twin!!.environment.devices.forEach{d->Text("${d.name}  •  ${d.state}",color=MindSpaceText,fontSize=13.sp);Text(d.deviceType,color=MindSpaceTextSecondary,fontSize=11.sp);Spacer(Modifier.height(7.dp))}}
  if(error!=null) Text("${error}",color=MindSpaceWarning,fontSize=12.sp)
  Spacer(Modifier.height(14.dp));PrimaryButton("Capture / Analyze Room →",onAnalysis,Modifier.fillMaxWidth())
 }
}
