package com.mindspaceai.ui.screens

import androidx.compose.foundation.background
import androidx.compose.material3.TextButton
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.ui.components.DashboardCard
import com.mindspaceai.ui.theme.MindSpaceBackground
import com.mindspaceai.ui.theme.MindSpaceCyan
import com.mindspaceai.ui.theme.MindSpaceText
import com.mindspaceai.ui.theme.MindSpaceTextSecondary

@Composable
fun DashboardScreen(
    onUploadEEG: () -> Unit,
    onVirtualEnvironment: () -> Unit,
    onDigitalTwin: () -> Unit,
    onHistory: () -> Unit,
    onLogout:() -> Unit
)
{
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MindSpaceBackground)
            .verticalScroll(rememberScrollState())
            .padding(
                horizontal = 20.dp,
                vertical = 24.dp
            )
    ) {

        Spacer(
            modifier = Modifier.height(8.dp)
        )

        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {

            Column {
                Text(
                    text = "MindSpaceAI",
                    color = MindSpaceText,
                    fontSize = 22.sp,
                    fontWeight = FontWeight.Bold
                )

                Spacer(
                    modifier = Modifier.height(4.dp)
                )

                Text(
                    text = "Think · Detect · Control",
                    color = MindSpaceCyan,
                    fontSize = 11.sp
                )
            }
            TextButton(
                onClick = onLogout
            ) {
                Text(
                    text = "Logout",
                    color = MindSpaceTextSecondary,
                )
            }

            Text(
                text = "◉",
                color = MindSpaceCyan,
                fontSize = 28.sp
            )
        }

        Spacer(
            modifier = Modifier.height(30.dp)
        )

        Text(
            text = "Welcome, User!",
            color = MindSpaceText,
            fontSize = 26.sp,
            fontWeight = FontWeight.Bold
        )

        Spacer(
            modifier = Modifier.height(6.dp)
        )

        Text(
            text = "Control your environment with your mind.",
            color = MindSpaceTextSecondary,
            fontSize = 14.sp
        )

        Spacer(
            modifier = Modifier.height(24.dp)
        )

        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(12.dp)
        ) {

            DashboardCard(
                icon = "📄",
                title = "Upload EEG File",
                description = "Upload your EEG file for intention detection.",
                onClick = onUploadEEG,
                modifier = Modifier.weight(1f)
            )

            DashboardCard(
                icon = "🏠",
                title = "Virtual Environment",
                description = "Test your detected intention in 3D space.",
                onClick = onVirtualEnvironment,
                modifier = Modifier.weight(1f)
            )
        }

        Spacer(
            modifier = Modifier.height(12.dp)
        )

        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(12.dp)
        ) {

            DashboardCard(
                icon = "◇",
                title = "Digital Twin",
                description = "Create a digital twin of your room.",
                onClick = onDigitalTwin,
                modifier = Modifier.weight(1f)
            )

            DashboardCard(
                icon = "◷",
                title = "History",
                description = "View your previous sessions and records.",
                onClick = onHistory,
                modifier = Modifier.weight(1f)
            )
        }

        Spacer(
            modifier = Modifier.height(20.dp)
        )

        Column(
            modifier = Modifier
                .fillMaxWidth()
                .background(
                    color = com.mindspaceai.ui.theme.MindSpaceSurface,
                    shape = androidx.compose.foundation.shape.RoundedCornerShape(16.dp)
                )
                .padding(18.dp)
        ) {

            Text(
                text = "ⓘ  Quick Info",
                color = MindSpaceCyan,
                fontSize = 15.sp,
                fontWeight = FontWeight.SemiBold
            )

            Spacer(
                modifier = Modifier.height(10.dp)
            )

            Text(
                text = "Our system detects your actual intention even if you think for different durations. The most confident intention is selected automatically.",
                color = MindSpaceTextSecondary,
                fontSize = 12.sp,
                lineHeight = 18.sp
            )
        }

        Spacer(
            modifier = Modifier.height(20.dp)
        )
    }
}