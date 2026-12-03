package com.mindspaceai.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.material3.Shapes
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.unit.dp
import androidx.compose.ui.graphics.Color

private val MindSpaceColorScheme = lightColorScheme(
    primary = MindSpacePrimary,
    onPrimary = Color.White,
    primaryContainer = MindSpaceAccentSurface,
    onPrimaryContainer = MindSpacePrimary,
    secondary = MindSpaceCyan,
    onSecondary = Color.White,
    tertiary = MindSpacePurple,
    onTertiary = Color.White,
    background = MindSpaceBackground,
    onBackground = MindSpaceText,
    surface = MindSpaceSurface,
    onSurface = MindSpaceText,
    surfaceVariant = MindSpaceSurfaceLight,
    onSurfaceVariant = MindSpaceTextSecondary,
    outline = MindSpaceOutline,
    error = MindSpaceWarning,
    onError = Color.White,
)

@Composable
@Suppress("UNUSED_PARAMETER")
fun MindSpaceAITheme(
    darkTheme: Boolean = false,
    content: @Composable () -> Unit,
) {
    MaterialTheme(
        colorScheme = MindSpaceColorScheme,
        typography = AppTypography,
        shapes = Shapes(
            small = RoundedCornerShape(8.dp),
            medium = RoundedCornerShape(12.dp),
            large = RoundedCornerShape(16.dp),
            extraLarge = RoundedCornerShape(20.dp),
        ),
        content = content,
    )
}
