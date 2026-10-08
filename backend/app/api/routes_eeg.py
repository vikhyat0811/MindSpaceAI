"""EEG / binary model inference API routes."""

from fastapi import APIRouter, HTTPException

from app.ai.inference import predict_eeg
from app.database.repositories.analysis import create_analysis_result
from app.database.repositories.eeg import create_eeg_record
from app.schemas.eeg import EEGPredictionResponse, EEGWindowRequest

router = APIRouter(prefix="/eeg", tags=["EEG"])


@router.post("/predict", response_model=EEGPredictionResponse)
def predict(request: EEGWindowRequest):
    """Run EEGNeX inference on one exact 20 x 1000 EEG window.

    Existing inference behavior is unchanged. When both user_id and
    session_id are supplied, the prediction is additionally persisted to
    MongoDB as an EEG record and analysis result.
    """
    try:
        request.validate_shape()
        result = predict_eeg(request.eeg_data)

        response = EEGPredictionResponse(**result)

        if request.user_id and request.session_id:
            record = create_eeg_record(
                user_id=request.user_id,
                session_id=request.session_id,
                file_name=request.file_name or "eeg_window",
                prediction=response.prediction,
                confidence=response.confidence,
            )
            analysis = create_analysis_result(
                user_id=request.user_id,
                session_id=request.session_id,
                eeg_record_id=record["_id"],
                predicted_intention=response.prediction,
                confidence=response.confidence,
                extracted_features={
                    "class_id": response.class_id,
                    "left_probability": response.left_probability,
                    "right_probability": response.right_probability,
                    "sampling_rate": request.sampling_rate,
                },
            )
            response.eeg_record_id = record["_id"]
            response.analysis_result_id = analysis["_id"]

        return response
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"EEG persistence failed: {exc}") from exc
