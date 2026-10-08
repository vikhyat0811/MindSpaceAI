package com.mindspaceai.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.repository.MindSpaceRepository
import com.mindspaceai.ui.components.DashboardCard
import com.mindspaceai.ui.components.StatusPill
import com.mindspaceai.ui.theme.*
import kotlinx.coroutines.launch

@Composable fun DashboardScreen(
    onUploadEEG:()->Unit,
    onVirtualEnvironment:()->Unit,
    onDigitalTwin:()->Unit,
    onHistory:()->Unit,
    onLogout:()->Unit,
    repository:MindSpaceRepository) {
    var status by remember {
        mutableStateOf("Checking backend…")
    };
    var ok by remember {
        mutableStateOf(false)
    };
    val scope= rememberCoroutineScope()
    LaunchedEffect(Unit) {
        try {
            status="Backend: ${repository.health().status}";
            ok=true
        }
        catch (e: Exception) {
            status = "Backend error: ${e.message}"
            ok = false
        }
    }
    Column(Modifier.fillMaxSize().background(MindSpaceBackground).verticalScroll(rememberScrollState()).padding(20.dp)) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement=Arrangement.SpaceBetween) { Column { Text("MindSpaceAI", color=MindSpaceText, fontSize=25.sp,fontWeight=FontWeight.Bold); Text("Think · Detect · Control",color=MindSpaceCyan,fontSize=12.sp) }; TextButton(onClick=onLogout){Text("Logout",color=MindSpaceTextSecondary)} }
        Spacer(Modifier.height(18.dp)); Text("Welcome, User",color=MindSpaceText,fontSize=21.sp,fontWeight=FontWeight.SemiBold); Text("Your intelligent environment control center.",color=MindSpaceTextSecondary,fontSize=13.sp)
        Spacer(Modifier.height(16.dp)); Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween){Text("System status",color=MindSpaceText,fontWeight=FontWeight.SemiBold); StatusPill(status,ok)}
        Spacer(Modifier.height(18.dp));
        DashboardCard("🧠","EEG Intent Detection","Connect an EEG window to EEGNeX and the temporal intent engine.",onUploadEEG); Spacer(Modifier.height(10.dp))
        DashboardCard("🌐","Virtual Environment","View the software simulation and execute supported test actions.",onVirtualEnvironment); Spacer(Modifier.height(10.dp))
        DashboardCard("🏠","Digital Twin","Read the current room/device state and confirm device actions.",onDigitalTwin); Spacer(Modifier.height(10.dp))
        DashboardCard("🗂","History","Prototype session history and details.",onHistory)
        Spacer(Modifier.height(18.dp)); Card(colors=CardDefaults.cardColors(MindSpaceSurface)){Column(Modifier.padding(16.dp)){Text("7-part architecture",color=MindSpaceText,fontWeight=FontWeight.SemiBold);Spacer(Modifier.height(6.dp));Text("AI Model → Temporal Engine → Agentic AI → Digital Twin → MongoDB → Android UI → Full Integration",color=MindSpaceTextSecondary,fontSize=12.sp,lineHeight=18.sp);Spacer(Modifier.height(8.dp));Text("Agentic AI and MongoDB persistence are backend stages currently marked pending/teammate-owned.",color=MindSpaceWarning,fontSize=11.sp)}}
    }
}
