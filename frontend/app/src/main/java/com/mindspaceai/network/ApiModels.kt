package com.mindspaceai.network

import com.google.gson.annotations.SerializedName

data class RootResponse(val message: String)
data class HealthResponse(val status: String)

data class EEGWindowRequest(
    @SerializedName("eeg_data") val eegData: List<List<Float>>,
    @SerializedName("sampling_rate") val samplingRate: Int = 250
)
data class EEGPredictionResponse(
    val prediction: String,
    @SerializedName("class_id") val classId: Int,
    @SerializedName("left_probability") val leftProbability: Double,
    @SerializedName("right_probability") val rightProbability: Double,
    val confidence: Double
)

data class TemporalChunkRequest(
    @SerializedName("eeg_data") val eegData: List<List<Float>>,
    @SerializedName("sampling_rate") val samplingRate: Int = 250
)
data class IntentEvent(
    val intent: String,
    val confidence: Double,
    @SerializedName("source_window_index") val sourceWindowIndex: Int,
    @SerializedName("start_sample") val startSample: Int,
    @SerializedName("end_sample") val endSample: Int,
    @SerializedName("event_type") val eventType: String,
    @SerializedName("transition_from") val transitionFrom: String? = null,
    @SerializedName("timestamp_utc") val timestampUtc: String? = null
)

data class DigitalTwinState(
    @SerializedName("twin_id") val twinId: String,
    @SerializedName("user_id") val userId: String?,
    val environment: EnvironmentState,
    val version: Int
)
data class EnvironmentState(
    @SerializedName("environment_id") val environmentId: String,
    val name: String,
    val devices: List<DeviceState>,
    val metadata: Map<String, Any?> = emptyMap()
)
data class DeviceState(
    @SerializedName("device_id") val deviceId: String,
    val name: String,
    @SerializedName("device_type") val deviceType: String,
    val state: String,
    val properties: Map<String, Any?> = emptyMap()
)
data class DigitalTwinActionRequest(
    @SerializedName("action_id") val actionId: String? = null,
    @SerializedName("device_id") val deviceId: String,
    @SerializedName("action_type") val actionType: String,
    val confirmed: Boolean = false
)
data class ActionResponse(
    @SerializedName("action_id") val actionId: String,
    val success: Boolean,
    @SerializedName("device_id") val deviceId: String,
    @SerializedName("action_type") val actionType: String,
    val message: String,
    @SerializedName("new_state") val newState: String?
)

data class VirtualEnvironmentState(
    @SerializedName("environment_id") val environmentId: String,
    val name: String,
    val objects: Map<String, VirtualObject> = emptyMap(),
    @SerializedName("last_execution") val lastExecution: Map<String, Any?>? = null
)
data class VirtualObject(
    @SerializedName("object_id") val objectId: String,
    val name: String,
    @SerializedName("object_type") val objectType: String,
    val position: Map<String, Any?>? = null,
    val state: String? = null,
    val properties: Map<String, Any?> = emptyMap(),
    @SerializedName("available_actions") val availableActions: List<String> = emptyList()
)

data class VirtualActionRequest(
    val action: String,
    val target: String,
    val value: Any? = null
)
data class VirtualActionResponse(
    val success: Boolean,
    val action: String,
    val target: String,
    val message: String,
    @SerializedName("device_state") val deviceState: Map<String, Any?>? = null,
    @SerializedName("object_state") val objectState: Map<String, Any?>? = null
)
