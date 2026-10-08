package com.mindspaceai.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.ui.components.ScreenScaffold
import com.mindspaceai.ui.theme.*

@Composable fun SessionDetailsScreen(onBack:()->Unit,onReturnDashboard:()->Unit){ScreenScaffold("Session Details",onBack){Card(colors=CardDefaults.cardColors(MindSpaceSurface)){Column(Modifier.padding(18.dp)){Text("Prototype Session",color=MindSpaceText,fontSize=18.sp);Spacer(Modifier.height(12.dp));Text("This screen is a UI placeholder until MongoDB session-history endpoints are exposed.",color=MindSpaceTextSecondary,fontSize=12.sp);Spacer(Modifier.height(16.dp));Text("Architecture: Android → FastAPI → MongoDB",color=MindSpaceCyan,fontSize=12.sp);Spacer(Modifier.height(16.dp));TextButton(onClick=onReturnDashboard){Text("Return to Dashboard")}}}}}
