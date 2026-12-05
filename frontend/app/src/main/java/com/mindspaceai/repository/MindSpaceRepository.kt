package com.mindspaceai.repository

import com.mindspaceai.network.*
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.RequestBody.Companion.toRequestBody
import okhttp3.RequestBody.Companion.asRequestBody
import java.io.File
import java.util.UUID

class MindSpaceRepository {
    private val api = ApiClient.apiService
    private val store = ApiClient.authSessionStore

    suspend fun health() = api.getHealth()
    suspend fun currentUser() = api.getCurrentUser().user

    fun hasAuthenticatedSession(): Boolean =
        store.accessToken() != null && store.sessionId() != null

    suspend fun register(name: String, email: String, password: String) =
        establishSession(api.register(RegistrationRequest(name, email, password)))

    suspend fun login(email: String, password: String) =
        establishSession(api.login(LoginRequest(email, password)))

    private suspend fun establishSession(auth: AuthResponse) {
        store.saveActiveRoomId(null)
        store.saveAccessToken(auth.accessToken)
        try {
            val session = api.createSession(
                SessionCreateRequest(sessionId = "android-${UUID.randomUUID()}"),
            )
            store.saveSessionId(session.id)
            store.saveLastIntentEventId(null)
            store.saveLastIntent(null)
        } catch (error: Exception) {
            store.clear()
            throw error
        }
    }

    fun logout() = store.clear()

    private fun requireSessionId(): String =
        store.sessionId() ?: throw IllegalStateException("Sign in to create an active session first.")

    fun activeRoomId(): String = store.activeRoomId() ?: "room_default"
    fun saveActiveRoom(roomId: String?) = store.saveActiveRoomId(roomId)
    suspend fun getVirtualRooms() = api.getVirtualRooms().rooms
    suspend fun getDigitalTwins() = api.getDigitalTwins().twins
    suspend fun createVirtualRoom(name: String) = api.createVirtualRoom(VirtualRoomCreateRequest(name))
    suspend fun renameVirtualRoom(roomId: String, name: String) =
        api.renameVirtualRoom(roomId, VirtualRoomCreateRequest(name))
    suspend fun deleteVirtualRoom(roomId: String) = api.deleteVirtualRoom(roomId)

    suspend fun analyzeRoomVideo(video: File, roomId: String = activeRoomId()): RoomAnalysisResponse {
        require(video.isFile && video.length() > 0L) { "Choose a non-empty room video." }
        require(video.length() <= 100L * 1024 * 1024) { "Room video must be 100 MiB or smaller." }
        val body = video.asRequestBody("application/octet-stream".toMediaType())
        return api.analyzeRoom(roomId, video.name, body)
    }

    suspend fun importRoomDevices(
        devices: List<DeviceCreateRequest>,
        roomId: String = activeRoomId(),
    ): RoomDeviceImportResponse {
        require(devices.isNotEmpty()) { "Select at least one device to add." }
        return api.importRoomDevices(roomId, RoomDeviceImportRequest(devices))
    }

    suspend fun predictEeg(data: List<List<Float>>, fileName: String? = null) =
        api.predictEeg(
            EEGWindowRequest(
                eegData = data,
                sessionId = requireSessionId(),
                fileName = fileName,
            ),
        )

    suspend fun uploadEegRecording(fileName: String, contents: ByteArray): EEGUploadResponse {
        require(contents.isNotEmpty()) { "The selected EEG recording is empty." }
        require(contents.size <= 64 * 1024 * 1024) { "Recording exceeds the 64 MiB upload limit." }
        val response = api.uploadEegRecording(
            fileName = fileName,
            sessionId = requireSessionId(),
            roomId = activeRoomId(),
            body = contents.toRequestBody("application/octet-stream".toMediaType()),
        )
        val lastEvent = response.intentEvents.lastOrNull()
        store.saveLastIntentEventId(lastEvent?.eventId?.takeIf { lastEvent.intent != "NO INTENT" })
        store.saveLastIntent(lastEvent?.intent?.takeIf { it != "NO INTENT" })
        return response
    }

    suspend fun processTemporal(
        data: List<List<Float>>,
        eegRecordId: String? = null,
        endOfStream: Boolean = false,
    ): TemporalProcessResponse {
        val response = api.processTemporal(
            TemporalChunkRequest(
                eegData = data,
                sessionId = requireSessionId(),
                eegRecordId = eegRecordId,
                endOfStream = endOfStream,
                roomId = activeRoomId(),
            ),
        )
        if (response.intentEvents.isNotEmpty()) {
            val lastEvent = response.intentEvents.last()
            store.saveLastIntentEventId(lastEvent.eventId.takeIf { lastEvent.intent != "NO INTENT" })
            store.saveLastIntent(lastEvent.intent.takeIf { lastEvent.intent != "NO INTENT" })
        }
        return response
    }

    suspend fun resetTemporal() {
        api.resetTemporal(SessionCreateRequest(sessionId = requireSessionId()))
        store.saveLastIntentEventId(null)
        store.saveLastIntent(null)
    }

    suspend fun getDigitalTwin() = api.getDigitalTwin(activeRoomId())

    suspend fun getIntentActionMappings() = api.getAgenticAiPreferences(activeRoomId()).intentToAction

    suspend fun saveIntentActionMapping(intent: String, mapping: IntentActionMapping) =
        api.updateAgenticAiPreferences(
            activeRoomId(),
            IntentActionPreferencesRequest(intentToAction = mapOf(intent to mapping)),
        ).intentToAction

    fun lastIntentEventId(): String? = store.lastIntentEventId()
    fun lastIntent(): String? = store.lastIntent()

    suspend fun executeDigitalTwinAction(deviceId: String, action: String, intentEventId: String? = null) =
        api.executeDigitalTwinAction(
            DigitalTwinActionRequest(
                deviceId = deviceId,
                actionType = action,
                confirmed = true,
                sessionId = requireSessionId(),
                intentEventId = intentEventId ?: store.lastIntentEventId()
                    ?: throw IllegalStateException("Process EEG and confirm a stable intent before executing an action."),
                roomId = activeRoomId(),
            ),
        )

    suspend fun getVirtualEnvironment() = api.getVirtualEnvironment(activeRoomId())
    suspend fun clearVirtualEnvironmentSelection(roomId: String = activeRoomId()) =
        api.clearVirtualEnvironmentSelection(roomId)
    suspend fun getDeviceCatalog() = api.getDeviceCatalog()
    suspend fun addVirtualDevice(deviceType: String, name: String, additionalStates: List<DevicePropertyDefinition> = emptyList()) =
        api.addVirtualDevice(activeRoomId(), DeviceCreateRequest(deviceType = deviceType, name = name, additionalStates = additionalStates))
    suspend fun removeVirtualDevice(deviceId: String) = api.removeVirtualDevice(deviceId, activeRoomId())
    suspend fun getIntentWorkflowMapping() = api.getIntentWorkflowMapping(activeRoomId())
    suspend fun saveIntentWorkflowMapping(mapping: IntentWorkflowMapping) = api.saveIntentWorkflowMapping(activeRoomId(), mapping)
    suspend fun autoMapIntentWorkflow() = api.autoMapIntentWorkflow(activeRoomId())
    suspend fun confirmSequenceAction(actionId: String) = api.confirmSequenceAction(
        SequenceActionConfirmationRequest(
            actionId = actionId,
            sessionId = requireSessionId(),
            confirmed = true,
            roomId = activeRoomId(),
        ),
    )
    suspend fun executeVirtualAction(
        action: String,
        target: String,
        propertyName: String? = null,
        propertyValue: String? = null,
    ) =
        api.executeVirtualAction(
            VirtualActionRequest(
                action = action,
                target = target,
                sessionId = requireSessionId(),
                confirmed = true,
                roomId = activeRoomId(),
                propertyName = propertyName,
                propertyValue = propertyValue,
            ),
        )
}
