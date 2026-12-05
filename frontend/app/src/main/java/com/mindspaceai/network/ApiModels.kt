package com.mindspaceai.network

import com.google.gson.annotations.SerializedName

data class RootResponse(val message: String)
data class HealthResponse(val status: String, val database: String? = null)

data class LoginRequest(val email: String, val password: String)
data class RegistrationRequest(
    val name: String,
    val email: String,
    val password: String,
    val preferences: Map<String, Any?> = emptyMap(),
)
data class AuthUser(
    @SerializedName("_id") val id: String,
    val name: String,
    val email: String,
    val preferences: Map<String, Any?> = emptyMap(),
)
data class AuthResponse(
    @SerializedName("access_token") val accessToken: String,
    @SerializedName("token_type") val tokenType: String,
    val user: AuthUser,
)
data class CurrentUserResponse(val success: Boolean, val user: AuthUser)

data class SessionCreateRequest(@SerializedName("session_id") val sessionId: String)
data class SessionResponse(
    @SerializedName("_id") val id: String,
    @SerializedName("userId") val userId: String,
    @SerializedName("sessionId") val sessionId: String,
    val status: String,
)

data class IntentActionMapping(
    val tool: String,
    @SerializedName("target_device_id") val targetDeviceId: String,
)
data class AgenticAiPreferences(
    @SerializedName("intent_to_action") val intentToAction: Map<String, IntentActionMapping> = emptyMap(),
)
data class IntentActionPreferencesRequest(
    @SerializedName("intent_to_action") val intentToAction: Map<String, IntentActionMapping>,
)

data class EEGWindowRequest(
    @SerializedName("eeg_data") val eegData: List<List<Float>>,
    @SerializedName("sampling_rate") val samplingRate: Int = 250,
    @SerializedName("session_id") val sessionId: String,
    @SerializedName("file_name") val fileName: String? = null,
)
data class EEGPredictionResponse(
    val prediction: String,
    @SerializedName("class_id") val classId: Int,
    @SerializedName("left_probability") val leftProbability: Double,
    @SerializedName("right_probability") val rightProbability: Double,
    val confidence: Double,
    @SerializedName("eeg_record_id") val eegRecordId: String? = null,
    @SerializedName("analysis_result_id") val analysisResultId: String? = null,
)
data class EEGUploadResponse(
    val prediction: String,
    @SerializedName("class_id") val classId: Int,
    @SerializedName("left_probability") val leftProbability: Double,
    @SerializedName("right_probability") val rightProbability: Double,
    val confidence: Double,
    @SerializedName("eeg_record_id") val eegRecordId: String,
    @SerializedName("analysis_result_id") val analysisResultId: String,
    @SerializedName("sample_count") val sampleCount: Int,
    @SerializedName("window_predictions") val windowPredictions: List<EEGWindowPrediction> = emptyList(),
    @SerializedName("intent_sequence") val intentSequence: List<String> = emptyList(),
    @SerializedName("block_confidences") val blockConfidences: List<Double> = emptyList(),
    @SerializedName("intent_events") val intentEvents: List<IntentEvent>,
    @SerializedName("workflow_result") val workflowResult: IntentWorkflowResult,
)

data class EEGWindowPrediction(
    @SerializedName("window_index") val windowIndex: Int,
    @SerializedName("start_sample") val startSample: Int,
    @SerializedName("end_sample") val endSample: Int,
    @SerializedName("start_time") val startTime: Double,
    @SerializedName("end_time") val endTime: Double,
    val prediction: String,
    @SerializedName("class_id") val classId: Int,
    @SerializedName("left_probability") val leftProbability: Double,
    @SerializedName("right_probability") val rightProbability: Double,
    val confidence: Double,
)

data class TemporalChunkRequest(
    @SerializedName("eeg_data") val eegData: List<List<Float>>,
    @SerializedName("sampling_rate") val samplingRate: Int = 250,
    @SerializedName("session_id") val sessionId: String,
    @SerializedName("eeg_record_id") val eegRecordId: String? = null,
    @SerializedName("end_of_stream") val endOfStream: Boolean = false,
    @SerializedName("room_id") val roomId: String = "room_default",
)
data class IntentEvent(
    @SerializedName("event_id") val eventId: String?,
    @SerializedName("session_id") val sessionId: String?,
    val intent: String,
    val confidence: Double,
    @SerializedName("source_window_index") val sourceWindowIndex: Int,
    @SerializedName("start_time") val startTime: Double,
    @SerializedName("end_time") val endTime: Double,
    @SerializedName("event_type") val eventType: String,
    @SerializedName("transition_from") val transitionFrom: String? = null,
    val timestamp: String? = null,
)

data class TemporalProcessResponse(
    @SerializedName("window_predictions") val windowPredictions: List<EEGWindowPrediction>,
    @SerializedName("intent_sequence") val intentSequence: List<String>,
    @SerializedName("complete_intent_sequence") val completeIntentSequence: List<String>,
    @SerializedName("block_confidences") val blockConfidences: List<Double> = emptyList(),
    @SerializedName("intent_events") val intentEvents: List<IntentEvent>,
    @SerializedName("workflow_result") val workflowResult: IntentWorkflowResult? = null,
)

data class IntentWorkflowMapping(
    @SerializedName("device_selection") val deviceSelection: Map<String, String> = emptyMap(),
    @SerializedName("device_actions") val deviceActions: Map<String, Map<String, String>> = emptyMap(),
    @SerializedName("remove_sequence") val removeSequence: String = "RIGHT+RIGHT",
    @SerializedName("auto_mapped") val autoMapped: Boolean = false,
)
data class IntentWorkflowResult(
    val status: String,
    val message: String,
    @SerializedName("device_id") val deviceId: String? = null,
    @SerializedName("device_name") val deviceName: String? = null,
    @SerializedName("action_id") val actionId: String? = null,
    @SerializedName("action_type") val actionType: String? = null,
    @SerializedName("action_value") val actionValue: Int? = null,
    @SerializedName("property_name") val propertyName: String? = null,
    @SerializedName("property_value") val propertyValue: String? = null,
)
data class SequenceActionConfirmationRequest(
    @SerializedName("action_id") val actionId: String,
    @SerializedName("session_id") val sessionId: String,
    val confirmed: Boolean,
    @SerializedName("room_id") val roomId: String = "room_default",
)
data class SequenceActionExecutionResponse(
    val success: Boolean,
    @SerializedName("action_id") val actionId: String,
    @SerializedName("device_id") val deviceId: String,
    @SerializedName("action_type") val actionType: String,
    val message: String,
    @SerializedName("new_state") val newState: String?,
)

data class DigitalTwinState(
    @SerializedName("twin_id") val twinId: String,
    @SerializedName("user_id") val userId: String?,
    val environment: EnvironmentState,
    val version: Int,
    @SerializedName("room_id") val roomId: String = "room_default",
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
    val properties: Map<String, Any?> = emptyMap(),
    @SerializedName("property_options") val propertyOptions: Map<String, List<String>> = emptyMap(),
    @SerializedName("property_labels") val propertyLabels: Map<String, String> = emptyMap(),
)
data class DigitalTwinActionRequest(
    @SerializedName("action_id") val actionId: String? = null,
    @SerializedName("device_id") val deviceId: String,
    @SerializedName("action_type") val actionType: String,
    val confirmed: Boolean = false,
    @SerializedName("session_id") val sessionId: String,
    @SerializedName("intent_event_id") val intentEventId: String,
    @SerializedName("room_id") val roomId: String = "room_default",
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
    @SerializedName("last_execution") val lastExecution: Map<String, Any?>? = null,
    @SerializedName("selected_device_id") val selectedDeviceId: String? = null,
    @SerializedName("room_id") val roomId: String = "room_default",
)
data class SelectionClearResponse(
    val cleared: Boolean,
    @SerializedName("pending_action_cancelled") val pendingActionCancelled: Boolean = false,
)
data class DeviceCatalogItem(
    @SerializedName("device_type") val deviceType: String,
    val name: String,
    @SerializedName("available_actions") val availableActions: List<String>,
)
data class DeviceCreateRequest(
    @SerializedName("device_type") val deviceType: String,
    val name: String? = null,
    @SerializedName("additional_states") val additionalStates: List<DevicePropertyDefinition> = emptyList(),
)

data class DevicePropertyDefinition(
    val name: String,
    val options: List<String>,
    @SerializedName("initial_value") val initialValue: String,
)

data class DeviceMutationResponse(
    @SerializedName("device_id") val deviceId: String,
    val name: String,
    @SerializedName("deviceType") val deviceType: String,
    val state: String,
    val speed: Int? = null,
    val position: List<Float>? = null,
    @SerializedName("availableActions") val availableActions: List<String> = emptyList(),
    val properties: Map<String, Any?> = emptyMap(),
    @SerializedName("propertyOptions") val propertyOptions: Map<String, List<String>> = emptyMap(),
    @SerializedName("propertyLabels") val propertyLabels: Map<String, String> = emptyMap(),
)
data class VirtualObject(
    @SerializedName("object_id") val objectId: String,
    val name: String,
    @SerializedName("object_type") val objectType: String,
    val position: List<Float>? = null,
    val state: String? = null,
    val properties: Map<String, Any?> = emptyMap(),
    @SerializedName("available_actions") val availableActions: List<String> = emptyList(),
    @SerializedName("property_options") val propertyOptions: Map<String, List<String>> = emptyMap(),
    @SerializedName("property_labels") val propertyLabels: Map<String, String> = emptyMap(),
)

data class VirtualActionRequest(
    val action: String,
    val target: String,
    @SerializedName("session_id") val sessionId: String,
    val confirmed: Boolean,
    @SerializedName("room_id") val roomId: String = "room_default",
    @SerializedName("property_name") val propertyName: String? = null,
    @SerializedName("property_value") val propertyValue: String? = null,
)

data class VirtualRoomSummary(
    @SerializedName("room_id") val roomId: String,
    val name: String,
    @SerializedName("environment_id") val environmentId: String,
    @SerializedName("twin_id") val twinId: String,
    @SerializedName("device_count") val deviceCount: Int,
    val version: Int,
    @SerializedName("last_updated") val lastUpdated: String? = null,
)
data class VirtualRoomsResponse(val rooms: List<VirtualRoomSummary> = emptyList())
data class DigitalTwinsResponse(val twins: List<VirtualRoomSummary> = emptyList())
data class VirtualRoomCreateRequest(val name: String)
data class DetectedRoomDevice(
    @SerializedName("device_type") val deviceType: String,
    val label: String,
    val confidence: Double,
    @SerializedName("frame_sightings") val frameSightings: Int,
    @SerializedName("instance_number") val instanceNumber: Int = 1,
)
data class RoomAnalysisResponse(
    @SerializedName("room_id") val roomId: String,
    @SerializedName("sampled_frames") val sampledFrames: Int,
    @SerializedName("duration_seconds") val durationSeconds: Double,
    @SerializedName("detected_devices") val detectedDevices: List<DetectedRoomDevice> = emptyList(),
)
data class RoomDeviceImportRequest(val devices: List<DeviceCreateRequest>)
data class RoomDeviceImportResponse(
    @SerializedName("room_id") val roomId: String,
    @SerializedName("imported_count") val importedCount: Int,
    val devices: List<DeviceMutationResponse> = emptyList(),
)
data class VirtualActionResponse(
    val success: Boolean,
    val action: String,
    val target: String,
    val message: String,
    @SerializedName("device_state") val deviceState: Map<String, Any?>? = null,
    @SerializedName("object_state") val objectState: Map<String, Any?>? = null
)
