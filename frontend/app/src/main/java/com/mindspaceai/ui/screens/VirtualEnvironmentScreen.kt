package com.mindspaceai.ui.screens
import androidx.compose.material3.TextButton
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
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.ui.theme.MindSpaceBackground
import com.mindspaceai.ui.theme.MindSpacePrimary
import com.mindspaceai.ui.theme.MindSpaceSurface
import com.mindspaceai.ui.theme.MindSpaceText
import com.mindspaceai.ui.theme.MindSpaceTextSecondary


@Composable
fun VirtualEnvironmentScreen(
    onBack: () -> Unit,
    onStartSession: () -> Unit
) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MindSpaceBackground)
            .padding(
                horizontal = 20.dp,
                vertical = 18.dp
            )
    ) {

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

            Spacer(
                modifier = Modifier.size(8.dp)
            )

            Text(
                text = "Virtual Environment",
                color = MindSpaceText,
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold
            )
        }

        Spacer(
            modifier = Modifier.height(20.dp)
        )

        Column(
            modifier = Modifier
                .fillMaxWidth()
                .weight(1f)
                .background(
                    MindSpaceSurface,
                    RoundedCornerShape(18.dp)
                )
                .padding(18.dp)
        ) {

            Text(
                text = "3D Virtual Space",
                color = MindSpaceText,
                fontSize = 18.sp,
                fontWeight = FontWeight.SemiBold
            )

            Spacer(
                modifier = Modifier.height(8.dp)
            )

            Text(
                text = "Your detected intentions will be tested in this virtual environment.",
                color = MindSpaceTextSecondary,
                fontSize = 13.sp,
                lineHeight = 19.sp
            )

            Spacer(
                modifier = Modifier.height(24.dp)
            )

            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .weight(1f)
                    .background(
                        Color(0xFF0A1124),
                        RoundedCornerShape(16.dp)
                    ),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.Center
            ) {

                Text(
                    text = "🏠",
                    fontSize = 64.sp
                )

                Spacer(
                    modifier = Modifier.height(16.dp)
                )

                Text(
                    text = "Virtual Environment",
                    color = MindSpaceText,
                    fontSize = 17.sp,
                    fontWeight = FontWeight.SemiBold
                )

                Spacer(
                    modifier = Modifier.height(6.dp)
                )

                Text(
                    text = "Environment preview will appear here",
                    color = MindSpaceTextSecondary,
                    fontSize = 12.sp
                )
            }

            Spacer(
                modifier = Modifier.height(20.dp)
            )

            Text(
                text = "Environment Mapping",
                color = MindSpaceText,
                fontSize = 16.sp,
                fontWeight = FontWeight.SemiBold
            )

            Spacer(
                modifier = Modifier.height(12.dp)
            )

            EnvironmentMappingRow(
                icon = "▣",
                hand = "Left Hand",
                action = "TV (ON/OFF)"
            )

            EnvironmentMappingRow(
                icon = "✣",
                hand = "Right Hand",
                action = "Fan (ON/OFF)"
            )

            EnvironmentMappingRow(
                icon = "💡",
                hand = "Both Hands",
                action = "Light (ON/OFF)"
            )
        }

        Spacer(
            modifier = Modifier.height(16.dp)
        )

        Button(
            onClick = onStartSession,
            modifier = Modifier
                .fillMaxWidth()
                .height(54.dp),
            shape = RoundedCornerShape(14.dp),
            colors = ButtonDefaults.buttonColors(
                containerColor = MindSpacePrimary
            )
        ) {
            Text(
                text = "Start Session",
                fontSize = 16.sp,
                fontWeight = FontWeight.SemiBold
            )
        }
    }
}

@Composable
private fun EnvironmentMappingRow(
    icon: String,
    hand: String,
    action: String
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {

        Text(
            text = icon,
            color = com.mindspaceai.ui.theme.MindSpaceCyan,
            fontSize = 20.sp,
            modifier = Modifier.size(34.dp)
        )

        Text(
            text = hand,
            color = MindSpaceText,
            fontSize = 13.sp,
            modifier = Modifier.weight(1f)
        )

        Text(
            text = "→",
            color = MindSpaceTextSecondary,
            fontSize = 18.sp
        )

        Spacer(
            modifier = Modifier.size(8.dp)
        )

        Text(
            text = action,
            color = MindSpaceTextSecondary,
            fontSize = 12.sp
        )
    }
}
