package com.mindspaceai.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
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
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.runtime.LaunchedEffect
import kotlinx.coroutines.delay
import com.mindspaceai.ui.theme.MindSpaceBackground
import com.mindspaceai.ui.theme.MindSpaceCyan
import com.mindspaceai.ui.theme.MindSpacePrimary
import com.mindspaceai.ui.theme.MindSpaceSurface
import com.mindspaceai.ui.theme.MindSpaceText
import com.mindspaceai.ui.theme.MindSpaceTextSecondary

@Composable
fun DigitalTwinAnalysisScreen(
    onBack: () -> Unit,
    onComplete: () -> Unit
) {
    LaunchedEffect(Unit) {
        delay(3000)
        onComplete()
    }
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MindSpaceBackground)
            .padding(
                horizontal = 20.dp,
                vertical = 18.dp
            )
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
                    .background(Color.Transparent)
            )

            Spacer(
                modifier = Modifier.size(8.dp)
            )

            Text(
                text = "Digital Twin Analysis",
                color = MindSpaceText,
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold
            )
        }

        Spacer(
            modifier = Modifier.height(18.dp)
        )

        // Room preview
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(310.dp)
                .background(
                    color = Color(0xFF1B2032),
                    shape = RoundedCornerShape(16.dp)
                )
        ) {

            // Fake room
            Column(
                modifier = Modifier.fillMaxSize(),
                verticalArrangement = Arrangement.Center,
                horizontalAlignment = Alignment.CenterHorizontally
            ) {

                Text(
                    text = "🏠",
                    fontSize = 70.sp
                )

                Spacer(
                    modifier = Modifier.height(8.dp)
                )

                Text(
                    text = "Room Analysis",
                    color = MindSpaceTextSecondary,
                    fontSize = 13.sp
                )
            }

            // Fan detection box
            DetectionBox(
                text = "Fan",
                modifier = Modifier
                    .align(Alignment.TopCenter)
                    .padding(top = 28.dp)
            )

            // TV detection box
            DetectionBox(
                text = "TV",
                modifier = Modifier
                    .align(Alignment.CenterEnd)
                    .padding(end = 22.dp)
            )

            // Light detection box
            DetectionBox(
                text = "Light",
                modifier = Modifier
                    .align(Alignment.BottomStart)
                    .padding(
                        start = 28.dp,
                        bottom = 35.dp
                    )
            )
        }

        Spacer(
            modifier = Modifier.height(18.dp)
        )

        // Analysis card
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .background(
                    color = MindSpaceSurface,
                    shape = RoundedCornerShape(16.dp)
                )
                .padding(18.dp)
        ) {

            Text(
                text = "Analyzing Room...",
                color = MindSpaceText,
                fontSize = 17.sp,
                fontWeight = FontWeight.SemiBold
            )

            Spacer(
                modifier = Modifier.height(14.dp)
            )

            AnalysisStep(
                text = "Detecting objects"
            )

            AnalysisStep(
                text = "Classifying devices"
            )

            AnalysisStep(
                text = "Saving to digital twin model"
            )
        }

        Spacer(
            modifier = Modifier.weight(1f)
        )

        Text(
            text = "Analysis will automatically continue once the room is processed.",
            color = MindSpaceTextSecondary,
            fontSize = 11.sp
        )

        Spacer(
            modifier = Modifier.height(12.dp)
        )
    }
}

@Composable
private fun DetectionBox(
    text: String,
    modifier: Modifier = Modifier
) {
    Box(
        modifier = modifier
            .background(
                color = Color(0x66000000),
                shape = RoundedCornerShape(6.dp)
            )
            .border(
                width = 1.dp,
                color = MindSpaceCyan,
                shape = RoundedCornerShape(6.dp)
            )
            .padding(
                horizontal = 12.dp,
                vertical = 6.dp
            )
    ) {
        Text(
            text = text,
            color = MindSpaceCyan,
            fontSize = 12.sp,
            fontWeight = FontWeight.SemiBold
        )
    }
}

@Composable
private fun AnalysisStep(
    text: String
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 6.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {

        Text(
            text = "✓",
            color = Color(0xFF65D66F),
            fontSize = 17.sp,
            fontWeight = FontWeight.Bold
        )

        Spacer(
            modifier = Modifier.size(10.dp)
        )

        Text(
            text = text,
            color = MindSpaceTextSecondary,
            fontSize = 13.sp
        )
    }
}