package com.mindspaceai.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.network.VirtualEnvironmentState
import com.mindspaceai.repository.MindSpaceRepository
import com.mindspaceai.ui.components.*
import com.mindspaceai.ui.theme.*

@Composable fun VirtualEnvironmentScreen(repository:MindSpaceRepository,onBack:()->Unit){
 var env by remember{mutableStateOf<VirtualEnvironmentState?>(null)};var message by remember{mutableStateOf<String?>(null)};var busy by remember{mutableStateOf(false)};var pendingTarget by remember{mutableStateOf<String?>(null)}
 ScreenScaffold("Virtual Environment",onBack){Column(Modifier.verticalScroll(rememberScrollState())){
  LaunchedEffect(Unit){runCatching{repository.getVirtualEnvironment()}.onSuccess{env=it}.onFailure{message=it.message}}
  CardBox{Text("3D Virtual Space",color=MindSpaceText,fontSize=18.sp);Text("Software simulation / execution layer. Visual 3D rendering is pending.",color=MindSpaceTextSecondary,fontSize=12.sp);Spacer(Modifier.height(10.dp));StatusPill(if(env!=null)"Environment loaded"else"Loading…",env!=null)}
  Spacer(Modifier.height(12.dp));env?.objects?.values?.forEach{obj->CardBox{Text("${obj.name}  •  ${obj.objectType}",color=MindSpaceText,fontSize=15.sp);Text("State: ${obj.state ?: "—"}",color=MindSpaceCyan);Text("Actions: ${obj.availableActions.joinToString()}",color=MindSpaceTextSecondary,fontSize=11.sp);Spacer(Modifier.height(8.dp));Row(horizontalArrangement=Arrangement.spacedBy(8.dp)){if(obj.availableActions.contains("TURN_ON"))Button(enabled=!busy,onClick={pendingTarget=obj.objectId;busy=true}){Text("ON")};if(obj.availableActions.contains("TURN_OFF"))OutlinedButton(enabled=!busy,onClick={pendingTarget=obj.objectId;busy=true}){Text("OFF")}};LaunchedEffect(busy,pendingTarget){if(busy && pendingTarget==obj.objectId){try{val action=if(obj.state=="ON")"TURN_OFF" else "TURN_ON";message=repository.executeVirtualAction(action,obj.objectId).message;env=repository.getVirtualEnvironment()}catch(e:Exception){message=e.message};busy=false;pendingTarget=null}}};Spacer(Modifier.height(10.dp))}
  if(message!=null)Text(message!!,color=MindSpaceCyan,fontSize=12.sp)
 }}
}
