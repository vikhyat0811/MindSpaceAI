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
fun HistoryScreen(
    onBack: () -> Unit,
    onSessionClick: () -> Unit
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
                text = "History",
                color = MindSpaceText,
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold
            )
        }

        Spacer(modifier = Modifier.height(28.dp))

        Text(
            text = "Session History",
            color = MindSpaceText,
            fontSize = 24.sp,
            fontWeight = FontWeight.Bold
        )

        Spacer(modifier = Modifier.height(6.dp))

        Text(
            text = "Review your previous MindSpaceAI sessions.",
            color = MindSpaceTextSecondary,
            fontSize = 13.sp
        )

        Spacer(modifier = Modifier.height(24.dp))

        // Session 1
        HistoryCard(
            date = "30 Sep 2026",
            time = "12:45 PM",
            intention = "Right Hand",
            device = "Fan",
            action = "Fan switched ON",
            confidence = "72%",
            onClick = onSessionClick
        )

        Spacer(modifier = Modifier.height(14.dp))

        // Session 2
        HistoryCard(
            date = "29 Sep 2026",
            time = "06:20 PM",
            intention = "Left Hand",
            device = "TV",
            action = "TV switched ON",
            confidence = "84%",
            onClick = onSessionClick
        )

        Spacer(modifier = Modifier.height(14.dp))

        // Session 3
        HistoryCard(
            date = "28 Sep 2026",
            time = "09:10 AM",
            intention = "Both Hands",
            device = "Light",
            action = "Light switched OFF",
            confidence = "91%",
            onClick = onSessionClick
        )

        Spacer(modifier = Modifier.weight(1f))

        Text(
            text = "Showing recent sessions",
            color = MindSpaceTextSecondary,
            fontSize = 11.sp,
            modifier = Modifier.fillMaxWidth(),
            textAlign = TextAlign.Center
        )

        Spacer(modifier = Modifier.height(8.dp))
    }
}

@Composable
private fun HistoryCard(
    date: String,
    time: String,
    intention: String,
    device: String,
    action: String,
    confidence: String,
    onClick: () -> Unit
) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .background(
                color = MindSpaceSurface,
                shape = RoundedCornerShape(16.dp)
            )
            .padding(16.dp)
    ) {

        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column {
                Text(
                    text = date,
                    color = MindSpaceText,
                    fontSize = 14.sp,
                    fontWeight = FontWeight.SemiBold
                )

                Spacer(modifier = Modifier.height(3.dp))

                Text(
                    text = time,
                    color = MindSpaceTextSecondary,
                    fontSize = 11.sp
                )
            }

            Text(
                text = confidence,
                color = MindSpaceCyan,
                fontSize = 14.sp,
                fontWeight = FontWeight.Bold
            )
        }

        Spacer(modifier = Modifier.height(14.dp))

        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text(
                text = "Intention",
                color = MindSpaceTextSecondary,
                fontSize = 11.sp
            )

            Text(
                text = intention,
                color = MindSpaceText,
                fontSize = 12.sp,
                fontWeight = FontWeight.Medium
            )
        }

        Spacer(modifier = Modifier.height(8.dp))

        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text(
                text = "Device",
                color = MindSpaceTextSecondary,
                fontSize = 11.sp
            )

            Text(
                text = device,
                color = MindSpaceText,
                fontSize = 12.sp,
                fontWeight = FontWeight.Medium
            )
        }

        Spacer(modifier = Modifier.height(8.dp))

        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text(
                text = "Action",
                color = MindSpaceTextSecondary,
                fontSize = 11.sp
            )

            Text(
                text = action,
                color = MindSpacePrimary,
                fontSize = 12.sp,
                fontWeight = FontWeight.SemiBold
            )
        }

        Spacer(modifier = Modifier.height(12.dp))

        TextButton(
            onClick = onClick,
            modifier = Modifier.fillMaxWidth()
        ) {
            Text(
                text = "View Session Details →",
                color = MindSpaceCyan,
                fontSize = 12.sp
            )
        }
    }
}