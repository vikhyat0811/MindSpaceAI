package com.mindspaceai.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.repository.MindSpaceRepository
import retrofit2.HttpException
import com.mindspaceai.ui.components.BrandMark
import com.mindspaceai.ui.components.DashboardCard
import com.mindspaceai.ui.components.Eyebrow
import com.mindspaceai.ui.components.StatusPill
import com.mindspaceai.ui.theme.*

@Composable
fun DashboardScreen(
    onVirtualEnvironment: () -> Unit,
    onDigitalTwin: () -> Unit,
    onHistory: () -> Unit,
    onLogout: () -> Unit,
    repository: MindSpaceRepository,
) {
    var status by remember { mutableStateOf("Checking backend…") }
    var ok by remember { mutableStateOf(false) }

    LaunchedEffect(Unit) {
        try {
            val health = repository.health()
            repository.currentUser()
            status = "Backend: ${health.status} · signed in"
            ok = true
        } catch (e: Exception) {
            status = "Backend error: ${e.message}"
            ok = false
            if (e is HttpException && e.code() == 401) onLogout()
        }
    }

    Column(
        Modifier
            .fillMaxSize()
            .background(MindSpaceBackground)
            .windowInsetsPadding(WindowInsets.safeDrawing)
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 20.dp, vertical = 14.dp),
    ) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            BrandMark(Modifier.size(42.dp))
            Spacer(Modifier.width(11.dp))
            Column(Modifier.weight(1f)) {
                Text("MindSpaceAI", color = MindSpaceText, fontSize = 18.sp, fontWeight = FontWeight.SemiBold)
                Text("PERSONAL NEUROTECH WORKSPACE", color = MindSpaceTextSecondary, fontSize = 9.sp, letterSpacing = 0.8.sp)
            }
            TextButton(onClick = onLogout) { Text("Sign out", color = MindSpaceTextSecondary) }
        }

        Spacer(Modifier.height(22.dp))
        Surface(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(18.dp),
            color = MindSpacePrimary,
        ) {
            Column(Modifier.padding(horizontal = 21.dp, vertical = 23.dp)) {
                Eyebrow("Your workspace")
                Text(
                    "A clearer connection\nbetween thought and action.",
                    color = MindSpaceSurface,
                    fontSize = 24.sp,
                    lineHeight = 30.sp,
                    fontWeight = FontWeight.Medium,
                )
                Spacer(Modifier.height(8.dp))
                Text(
                    "Configure your rooms, explore their digital twins, and review session history.",
                    color = MindSpaceSurface.copy(alpha = 0.78f),
                    fontSize = 12.sp,
                    lineHeight = 18.sp,
                )
            }
        }

        Spacer(Modifier.height(15.dp))
        Surface(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(14.dp),
            color = MindSpaceSurface,
            border = androidx.compose.foundation.BorderStroke(1.dp, MindSpaceOutline),
        ) {
            Row(
                Modifier.padding(horizontal = 15.dp, vertical = 12.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Column(Modifier.weight(1f)) {
                    Text("Connection", color = MindSpaceText, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
                    Spacer(Modifier.height(3.dp))
                    Text(status, color = MindSpaceTextSecondary, fontSize = 11.sp, lineHeight = 16.sp)
                }
                Spacer(Modifier.width(10.dp))
                StatusPill(if (ok) "Connected" else "Check", ok)
            }
        }

        Spacer(Modifier.height(23.dp))
        Eyebrow("Workspace tools")
        Spacer(Modifier.height(9.dp))
        Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
            DashboardCard("01", "Virtual Rooms", "Create rooms, configure devices, and upload EEG from inside a room.", onVirtualEnvironment)
            DashboardCard("02", "Digital Twins", "Review the saved digital state of each room.", onDigitalTwin)
            DashboardCard("03", "Session history", "Browse the current session history experience.", onHistory)
        }

        Spacer(Modifier.height(20.dp))
        Surface(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(14.dp),
            color = MindSpaceSurfaceLight,
        ) {
            Column(Modifier.padding(16.dp)) {
                Eyebrow("How the prototype works")
                Spacer(Modifier.height(7.dp))
                Text(
                    "EEG recording  →  temporal intent  →  your confirmation  →  virtual device state",
                    color = MindSpaceText,
                    fontSize = 13.sp,
                    lineHeight = 20.sp,
                    fontWeight = FontWeight.Medium,
                )
                Spacer(Modifier.height(5.dp))
                Text(
                    "Actions are simulated in software. Contextual AI reasoning and physical device control are not connected yet.",
                    color = MindSpaceTextSecondary,
                    fontSize = 11.sp,
                    lineHeight = 17.sp,
                )
            }
        }
        Spacer(Modifier.height(12.dp))
    }
}
