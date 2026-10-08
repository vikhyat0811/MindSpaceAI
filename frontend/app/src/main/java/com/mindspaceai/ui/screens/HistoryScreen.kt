package com.mindspaceai.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.ui.components.ScreenScaffold
import com.mindspaceai.ui.theme.*

@Composable fun HistoryScreen(onBack:()->Unit,onSessionClick:()->Unit){ScreenScaffold("History",onBack){Card(colors=CardDefaults.cardColors(MindSpaceSurface)){Column(Modifier.padding(16.dp)){Text("Session persistence",color=MindSpaceText,fontSize=18.sp);Spacer(Modifier.height(6.dp));Text("MongoDB persistence is backend-owned and will be connected to Android through the integration layer.",color=MindSpaceTextSecondary,fontSize=12.sp);Spacer(Modifier.height(14.dp));Text("No live session records exposed by the current API yet.",color=MindSpaceWarning,fontSize=12.sp);Spacer(Modifier.height(12.dp));Button(onClick=onSessionClick){Text("View Prototype Session")}}}}}
