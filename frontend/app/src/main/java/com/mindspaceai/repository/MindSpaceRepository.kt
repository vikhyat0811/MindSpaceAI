package com.mindspaceai.repository

import com.mindspaceai.network.*

class MindSpaceRepository {
    private val api = ApiClient.apiService
    suspend fun health() = api.getHealth()
    suspend fun predictEeg(data: List<List<Float>>) = api.predictEeg(EEGWindowRequest(data))
    suspend fun processTemporal(data: List<List<Float>>) = api.processTemporal(TemporalChunkRequest(data))
    suspend fun resetTemporal() = api.resetTemporal()
    suspend fun getDigitalTwin() = api.getDigitalTwin()
    suspend fun executeDigitalTwinAction(deviceId: String, action: String) =
        api.executeDigitalTwinAction(DigitalTwinActionRequest(deviceId = deviceId, actionType = action, confirmed = true))
    suspend fun getVirtualEnvironment() = api.getVirtualEnvironment()
    suspend fun executeVirtualAction(action: String, target: String, value: Any? = null) =
        api.executeVirtualAction(VirtualActionRequest(action, target, value))
}
