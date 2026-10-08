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

@Composable fun ActionExecutionScreen(repository:MindSpaceRepository,device:DeviceState?,action:String,previousResult:ActionResponse?,onBack:()->Unit,onDone:()->Unit,onResult:(ActionResponse)->Unit){
 var running by remember{mutableStateOf(false)};var result by remember{mutableStateOf(previousResult)};var error by remember{mutableStateOf<String?>(null)}
 ScreenScaffold("Action Execution",onBack){
  CardBox{Text("Device Control",color=MindSpaceText,fontSize=18.sp);Spacer(Modifier.height(8.dp));Text("${device?.name ?: "Device"} • ${device?.state ?: "—"}",color=MindSpaceCyan);Text("Confirmed action: $action",color=MindSpaceTextSecondary);Spacer(Modifier.height(12.dp));if(result!=null){Text(if(result!!.success)"✓ Action Executed" else "Action Failed",color=if(result!!.success)MindSpaceSuccess else MindSpaceWarning,fontSize=18.sp);Text(result!!.message,color=MindSpaceTextSecondary,fontSize=12.sp)}else Text("Ready to execute through Digital Twin backend.",color=MindSpaceTextSecondary)}
 Spacer(Modifier.height(14.dp));PrimaryButton(if(running)"Executing…" else "Execute Action",{running=true;error=null},Modifier.fillMaxWidth(),!running && device!=null)
 if(error!=null)Text(error!!,color=MindSpaceWarning,fontSize=12.sp)
 Spacer(Modifier.height(8.dp));TextButton(onClick=onDone,Modifier.fillMaxWidth()){Text("Done")}
 LaunchedEffect(running){if(running && device!=null){try{val r=repository.executeDigitalTwinAction(device.deviceId,action);result=r;onResult(r)}catch(e:Exception){error=e.message};running=false}}
 }
}
