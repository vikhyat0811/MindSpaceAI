package com.mindspaceai.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mindspaceai.network.DigitalTwinState
import com.mindspaceai.repository.MindSpaceRepository
import com.mindspaceai.ui.components.*
import com.mindspaceai.ui.theme.*

@Composable
fun DigitalTwinScreen(repository: MindSpaceRepository, onBack: () -> Unit) {
    var twin by remember { mutableStateOf<DigitalTwinState?>(null) }
    var error by remember { mutableStateOf<String?>(null) }
    LaunchedEffect(Unit) {
        try {
            twin = repository.getDigitalTwin()
        } catch (e: Exception) {
            error = e.message
        }
    }

    ScreenScaffold("Digital Twin", onBack) {
        CardBox {
            Eyebrow("Persistent environment")
            Spacer(Modifier.height(6.dp))
            Text("Your room, represented digitally", color = MindSpaceText, fontSize = 19.sp, fontWeight = FontWeight.SemiBold)
            Spacer(Modifier.height(5.dp))
            Text("A live view of the devices and states saved to your account.", color = MindSpaceTextSecondary, fontSize = 12.sp, lineHeight = 18.sp)
            Spacer(Modifier.height(12.dp))
            StatusPill(
                when {
                    twin != null -> "Twin synchronized"
                    error != null -> "Connection issue"
                    else -> "Loading twin"
                },
                twin != null,
            )
            if (error != null) {
                Spacer(Modifier.height(9.dp))
                Text(error.orEmpty(), color = MindSpaceWarning, fontSize = 12.sp, lineHeight = 18.sp)
            }
        }

        twin?.let { current ->
            Spacer(Modifier.height(14.dp))
            Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                MetricTile("${current.environment.devices.size}", "DEVICES", Modifier.weight(1f))
                MetricTile("v${current.version}", "TWIN VERSION", Modifier.weight(1f))
            }
            Spacer(Modifier.height(14.dp))
            CardBox {
                Eyebrow("Environment")
                Spacer(Modifier.height(5.dp))
                Text(current.environment.name, color = MindSpaceText, fontSize = 17.sp, fontWeight = FontWeight.SemiBold)
                Text(current.environment.environmentId, color = MindSpaceTextSecondary, fontSize = 11.sp)
                Spacer(Modifier.height(12.dp))
                if (current.environment.devices.isEmpty()) {
                    EmptyState("No devices in this room", "Add devices from the Virtual Environment screen.")
                } else {
                    current.environment.devices.forEachIndexed { index, device ->
                        if (index > 0) Hairline()
                        Row(
                            Modifier.fillMaxWidth().padding(vertical = 11.dp),
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            Surface(
                                modifier = Modifier.size(34.dp),
                                shape = MaterialTheme.shapes.small,
                                color = MindSpaceAccentSurface,
                            ) {
                                Box(contentAlignment = Alignment.Center) {
                                    Text(device.name.take(1).uppercase(), color = MindSpacePrimary, fontSize = 12.sp, fontWeight = FontWeight.Bold)
                                }
                            }
                            Spacer(Modifier.width(11.dp))
                            Column(Modifier.weight(1f)) {
                                Text(device.name, color = MindSpaceText, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
                                Text(device.deviceType.replace('_', ' '), color = MindSpaceTextSecondary, fontSize = 11.sp)
                                device.properties
                                    .filter { (key, value) -> value != null && key !in setOf("position", "available_actions") }
                                    .forEach { (key, value) ->
                                        val label = device.propertyLabels[key]
                                            ?: key.replace('_', ' ').replaceFirstChar { it.uppercase() }
                                        Text("$label: $value", color = MindSpaceTextSecondary, fontSize = 11.sp)
                                    }
                            }
                            StatusPill(device.state, device.state.equals("ON", ignoreCase = true))
                        }
                    }
                }
            }
        }

    }
}
