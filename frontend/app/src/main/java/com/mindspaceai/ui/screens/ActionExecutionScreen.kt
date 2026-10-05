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
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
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
fun ActionExecutionScreen(
    onBack: () -> Unit,
    onDone: () -> Unit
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
                text = "Action Execution",
                color = MindSpaceText,
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold
            )
        }

        Spacer(modifier = Modifier.height(45.dp))

        // Success icon
        Text(
            text = "✓",
            color = MindSpaceCyan,
            fontSize = 64.sp,
            fontWeight = FontWeight.Bold,
            modifier = Modifier.fillMaxWidth(),
            textAlign = TextAlign.Center
        )

        Spacer(modifier = Modifier.height(18.dp))

        Text(
            text = "Action Executed",
            color = MindSpaceText,
            fontSize = 26.sp,
            fontWeight = FontWeight.Bold,
            modifier = Modifier.fillMaxWidth(),
            textAlign = TextAlign.Center
        )

        Spacer(modifier = Modifier.height(8.dp))

        Text(
            text = "Your intention has been successfully processed.",
            color = MindSpaceTextSecondary,
            fontSize = 14.sp,
            modifier = Modifier.fillMaxWidth(),
            textAlign = TextAlign.Center
        )

        Spacer(modifier = Modifier.height(35.dp))

        // Execution card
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
                text = "Device Control",
                color = MindSpaceCyan,
                fontSize = 15.sp,
                fontWeight = FontWeight.SemiBold
            )

            Spacer(modifier = Modifier.height(20.dp))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(
                    text = "Detected Intention",
                    color = MindSpaceTextSecondary,
                    fontSize = 13.sp
                )

                Text(
                    text = "Right Hand",
                    color = MindSpaceText,
                    fontSize = 13.sp,
                    fontWeight = FontWeight.SemiBold
                )
            }

            Spacer(modifier = Modifier.height(14.dp))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(
                    text = "Device",
                    color = MindSpaceTextSecondary,
                    fontSize = 13.sp
                )

                Text(
                    text = "Fan",
                    color = MindSpaceText,
                    fontSize = 13.sp,
                    fontWeight = FontWeight.SemiBold
                )
            }

            Spacer(modifier = Modifier.height(14.dp))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(
                    text = "Previous State",
                    color = MindSpaceTextSecondary,
                    fontSize = 13.sp
                )

                Text(
                    text = "OFF",
                    color = MindSpaceTextSecondary,
                    fontSize = 13.sp
                )
            }

            Spacer(modifier = Modifier.height(14.dp))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(
                    text = "Current State",
                    color = MindSpaceTextSecondary,
                    fontSize = 13.sp
                )

                Text(
                    text = "ON",
                    color = MindSpaceCyan,
                    fontSize = 14.sp,
                    fontWeight = FontWeight.Bold
                )
            }
        }

        Spacer(modifier = Modifier.height(20.dp))

        Text(
            text = "The fan has been switched ON based on your detected intention.",
            color = MindSpaceTextSecondary,
            fontSize = 13.sp,
            modifier = Modifier.fillMaxWidth(),
            textAlign = TextAlign.Center
        )

        Spacer(modifier = Modifier.weight(1f))

        Button(
            onClick = onDone,
            modifier = Modifier
                .fillMaxWidth()
                .height(54.dp),
            shape = RoundedCornerShape(14.dp),
            colors = ButtonDefaults.buttonColors(
                containerColor = MindSpacePrimary
            )
        ) {
            Text(
                text = "Done",
                fontSize = 15.sp,
                fontWeight = FontWeight.SemiBold
            )
        }

        Spacer(modifier = Modifier.height(8.dp))
    }
}