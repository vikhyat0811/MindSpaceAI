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
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.ui.theme.MindSpaceBackground
import com.mindspaceai.ui.theme.MindSpaceCyan
import com.mindspaceai.ui.theme.MindSpacePrimary
import com.mindspaceai.ui.theme.MindSpaceSurface
import com.mindspaceai.ui.theme.MindSpaceText
import com.mindspaceai.ui.theme.MindSpaceTextSecondary

@Composable
fun DigitalTwinReadyScreen(
    onBack: () -> Unit,
    onProceed: () -> Unit
) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MindSpaceBackground)
            .padding(horizontal = 20.dp, vertical = 18.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {

        // Header
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = "←",
                color = MindSpaceText,
                fontSize = 28.sp,
                modifier = Modifier
                    .size(44.dp)
            )

            Spacer(
                modifier = Modifier.size(8.dp)
            )

            Text(
                text = "Digital Twin Ready",
                color = MindSpaceText,
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold
            )
        }

        Spacer(
            modifier = Modifier.height(42.dp)
        )

        // Success icon
        Text(
            text = "✓",
            color = MindSpaceCyan,
            fontSize = 58.sp,
            fontWeight = FontWeight.Bold
        )

        Spacer(
            modifier = Modifier.height(18.dp)
        )

        Text(
            text = "Digital Twin Created Successfully!",
            color = MindSpaceText,
            fontSize = 20.sp,
            fontWeight = FontWeight.Bold
        )

        Spacer(
            modifier = Modifier.height(10.dp)
        )

        Text(
            text = "We have detected and saved the following devices in your room.",
            color = MindSpaceTextSecondary,
            fontSize = 13.sp,
            modifier = Modifier.fillMaxWidth(),
            textAlign = androidx.compose.ui.text.style.TextAlign.Center
        )

        Spacer(
            modifier = Modifier.height(28.dp)
        )

        // Device list
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .background(
                    color = MindSpaceSurface,
                    shape = RoundedCornerShape(16.dp)
                )
                .padding(vertical = 8.dp)
        ) {

            DeviceRow(
                icon = "🖥",
                name = "TV"
            )

            DeviceRow(
                icon = "🌀",
                name = "Fan"
            )

            DeviceRow(
                icon = "💡",
                name = "Light"
            )
        }

        Spacer(
            modifier = Modifier.height(18.dp)
        )

        // JSON information
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .background(
                    color = MindSpaceSurface,
                    shape = RoundedCornerShape(14.dp)
                )
                .padding(16.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {

            Text(
                text = "ℹ",
                color = MindSpaceCyan,
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold
            )

            Spacer(
                modifier = Modifier.size(12.dp)
            )

            Text(
                text = "This information is saved in a JSON file and will be used for future sessions.",
                color = MindSpaceTextSecondary,
                fontSize = 12.sp
            )
        }

        Spacer(
            modifier = Modifier.weight(1f)
        )

        // Proceed button
        Button(
            onClick = onProceed,
            modifier = Modifier
                .fillMaxWidth()
                .height(54.dp),
            shape = RoundedCornerShape(14.dp),
            colors = ButtonDefaults.buttonColors(
                containerColor = MindSpacePrimary
            )
        ) {
            Text(
                text = "Proceed to Control",
                color = MindSpaceText,
                fontSize = 15.sp,
                fontWeight = FontWeight.SemiBold
            )
        }
    }
}

@Composable
private fun DeviceRow(
    icon: String,
    name: String
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(
                horizontal = 18.dp,
                vertical = 14.dp
            ),
        verticalAlignment = Alignment.CenterVertically
    ) {

        Text(
            text = icon,
            fontSize = 22.sp
        )

        Spacer(
            modifier = Modifier.size(14.dp)
        )

        Text(
            text = name,
            color = MindSpaceText,
            fontSize = 15.sp,
            fontWeight = FontWeight.Medium
        )

        Spacer(
            modifier = Modifier.weight(1f)
        )

        Text(
            text = "›",
            color = MindSpaceTextSecondary,
            fontSize = 24.sp
        )
    }
}