package com.mindspaceai.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.ui.theme.MindSpaceBackground
import com.mindspaceai.ui.theme.MindSpaceCyan
import com.mindspaceai.ui.theme.MindSpacePrimary
import com.mindspaceai.ui.theme.MindSpaceSurface
import com.mindspaceai.ui.theme.MindSpaceText
import com.mindspaceai.ui.theme.MindSpaceTextSecondary

@Composable
fun SessionDetailsScreen(
    onBack: () -> Unit,
    onReturnDashboard: () -> Unit
) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MindSpaceBackground)
            .padding(horizontal = 20.dp, vertical = 18.dp)
    ) {

        // Header
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically
        ) {
            TextButton(
                onClick = onBack,
                modifier = Modifier.size(44.dp),
                contentPadding = androidx.compose.foundation.layout.PaddingValues(0.dp)
            ) {
                Text(
                    text = "←",
                    color = MindSpaceText,
                    fontSize = 28.sp
                )
            }

            Spacer(modifier = Modifier.size(8.dp))

            Text(
                text = "Session Details",
                color = MindSpaceText,
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold
            )
        }

        Spacer(modifier = Modifier.height(28.dp))

        Text(
            text = "Session Overview",
            color = MindSpaceText,
            fontSize = 24.sp,
            fontWeight = FontWeight.Bold
        )

        Spacer(modifier = Modifier.height(6.dp))

        Text(
            text = "30 Sep 2026 · 12:45 PM",
            color = MindSpaceTextSecondary,
            fontSize = 13.sp
        )

        Spacer(modifier = Modifier.height(24.dp))

        // Intention card
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .background(
                    color = MindSpaceSurface,
                    shape = RoundedCornerShape(18.dp)
                )
                .padding(20.dp)
        ) {

            Text(
                text = "Detected Intention",
                color = MindSpaceCyan,
                fontSize = 15.sp,
                fontWeight = FontWeight.SemiBold
            )

            Spacer(modifier = Modifier.height(18.dp))

            Text(
                text = "Right Hand",
                color = MindSpaceText,
                fontSize = 26.sp,
                fontWeight = FontWeight.Bold
            )

            Spacer(modifier = Modifier.height(18.dp))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(
                    text = "Confidence",
                    color = MindSpaceTextSecondary,
                    fontSize = 12.sp
                )

                Text(
                    text = "72%",
                    color = MindSpaceCyan,
                    fontSize = 14.sp,
                    fontWeight = FontWeight.Bold
                )
            }

            Spacer(modifier = Modifier.height(12.dp))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(
                    text = "Device",
                    color = MindSpaceTextSecondary,
                    fontSize = 12.sp
                )

                Text(
                    text = "Fan",
                    color = MindSpaceText,
                    fontSize = 13.sp,
                    fontWeight = FontWeight.SemiBold
                )
            }
        }

        Spacer(modifier = Modifier.height(16.dp))

        // Action details
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .background(
                    color = MindSpaceSurface,
                    shape = RoundedCornerShape(18.dp)
                )
                .padding(20.dp)
        ) {

            Text(
                text = "Action Details",
                color = MindSpaceCyan,
                fontSize = 15.sp,
                fontWeight = FontWeight.SemiBold
            )

            Spacer(modifier = Modifier.height(18.dp))

            DetailRow(
                label = "Previous State",
                value = "OFF"
            )

            Spacer(modifier = Modifier.height(12.dp))

            DetailRow(
                label = "Requested Action",
                value = "Switch ON"
            )

            Spacer(modifier = Modifier.height(12.dp))

            DetailRow(
                label = "Final State",
                value = "ON"
            )

            Spacer(modifier = Modifier.height(12.dp))

            DetailRow(
                label = "Status",
                value = "Executed Successfully"
            )
        }

        Spacer(modifier = Modifier.height(16.dp))

        // System information
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .background(
                    color = MindSpaceSurface,
                    shape = RoundedCornerShape(18.dp)
                )
                .padding(20.dp)
        ) {

            Text(
                text = "System Information",
                color = MindSpaceCyan,
                fontSize = 15.sp,
                fontWeight = FontWeight.SemiBold
            )

            Spacer(modifier = Modifier.height(16.dp))

            DetailRow(
                label = "Detection",
                value = "EEG / Intent Engine"
            )

            Spacer(modifier = Modifier.height(10.dp))

            DetailRow(
                label = "Environment",
                value = "Digital Twin"
            )

            Spacer(modifier = Modifier.height(10.dp))

            DetailRow(
                label = "Execution",
                value = "Device Control"
            )
        }

        Spacer(modifier = Modifier.weight(1f))

        Text(
            text = "Session recorded successfully.",
            color = MindSpaceTextSecondary,
            fontSize = 12.sp,
            modifier = Modifier.fillMaxWidth(),
            textAlign = TextAlign.Center
        )

        Spacer(modifier = Modifier.height(12.dp))

        TextButton(
            onClick = onReturnDashboard,
            modifier = Modifier.fillMaxWidth()
        ) {
            Text(
                text = "Return to Dashboard",
                color = MindSpacePrimary,
                fontSize = 14.sp,
                fontWeight = FontWeight.SemiBold
            )
        }

        Spacer(modifier = Modifier.height(6.dp))
    }
}

@Composable
private fun DetailRow(
    label: String,
    value: String
) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(
            text = label,
            color = MindSpaceTextSecondary,
            fontSize = 12.sp
        )

        Text(
            text = value,
            color = MindSpaceText,
            fontSize = 12.sp,
            fontWeight = FontWeight.SemiBold
        )
    }
}