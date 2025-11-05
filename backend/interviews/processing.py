import cv2
import numpy as np
from typing import Dict, Any, List
import os
import tempfile

import mediapipe as mp
from fer import FER
from moviepy.editor import VideoFileClip


def _adaptive_frame_indices(total_frames: int, fps: float, target_fps: float = 4.0) -> List[int]:
    if fps <= 0:
        step = max(1, int(30 / target_fps))
        return list(range(0, total_frames, step))
    step = max(1, int(fps / target_fps))
    return list(range(0, total_frames, step))


def _normalize_score(value: float, min_v: float, max_v: float) -> float:
    value = max(min_v, min(max_v, value))
    return round(10.0 * (value - min_v) / (max_v - min_v + 1e-9), 2)


def _ensure_mp4_readable_path(video_path: str) -> str:
    _, ext = os.path.splitext(video_path.lower())
    if ext != ".webm":
        return video_path
    # Transcode WEBM -> MP4 next to the original file
    target_path = video_path[:-5] + ".mp4"
    try:
        with VideoFileClip(video_path) as clip:
            clip.write_videofile(target_path, codec="libx264", audio_codec="aac", verbose=False, logger=None)
        return target_path
    except Exception:
        # Fallback: try to read original if transcode fails
        return video_path


def analyze_video_visual(video_path: str) -> Dict[str, Any]:
    readable_path = _ensure_mp4_readable_path(video_path)
    cap = cv2.VideoCapture(readable_path)
    if not cap.isOpened():
        raise ValueError("Could not open video")

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
    indices = _adaptive_frame_indices(total_frames, fps, 4.0)

    mp_face_mesh = mp.solutions.face_mesh.FaceMesh(static_image_mode=True, max_num_faces=1)
    mp_pose = mp.solutions.pose.Pose(static_image_mode=True)
    emotion_detector = FER(mtcnn=False)

    gaze_forward_count = 0
    head_stability_values: List[float] = []
    posture_stability_values: List[float] = []
    expression_counts: List[Dict[str, float]] = []

    prev_head_angle = None
    prev_pose_y = None

    for idx in indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = cap.read()
        if not ret:
            continue
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Face mesh for gaze + head pose proxy
        face_res = mp_face_mesh.process(rgb)
        if face_res.multi_face_landmarks:
            lm = face_res.multi_face_landmarks[0]
            ih, iw = rgb.shape[0], rgb.shape[1]
            # eye landmarks rough indices
            left_eye_idx = 33
            right_eye_idx = 263
            nose_tip_idx = 1
            left = lm.landmark[left_eye_idx]
            right = lm.landmark[right_eye_idx]
            nose = lm.landmark[nose_tip_idx]
            eye_mid_x = (left.x + right.x) / 2.0
            # Gaze heuristic: if nose roughly centered horizontally
            if 0.4 <= eye_mid_x <= 0.6:
                gaze_forward_count += 1

            # Head stability heuristic using nose x delta between frames
            head_angle = nose.x
            if prev_head_angle is not None:
                head_stability_values.append(abs(head_angle - prev_head_angle))
            prev_head_angle = head_angle

        # Pose for posture stability (shoulders y variance proxy)
        pose_res = mp_pose.process(rgb)
        if pose_res.pose_landmarks:
            shoulders = [11, 12]  # left/right shoulder
            y_vals = []
            for sid in shoulders:
                p = pose_res.pose_landmarks.landmark[sid]
                y_vals.append(p.y)
            mean_y = float(np.mean(y_vals)) if y_vals else None
            if mean_y is not None and prev_pose_y is not None:
                posture_stability_values.append(abs(mean_y - prev_pose_y))
            prev_pose_y = mean_y if mean_y is not None else prev_pose_y

        # Emotions (FER)
        try:
            emotions = emotion_detector.detect_emotions(rgb)
            if emotions:
                expression_counts.append(emotions[0].get('emotions', {}))
        except Exception:
            pass

    cap.release()

    total_samples = max(1, len(indices))
    eye_contact_ratio = gaze_forward_count / total_samples
    head_pose_stability = 1.0 - float(np.mean(head_stability_values)) if head_stability_values else 0.8
    posture_stability = 1.0 - float(np.mean(posture_stability_values)) if posture_stability_values else 0.8

    # Expression variety: how spread emotions are across categories
    variety = 0.0
    if expression_counts:
        keys = set().union(*[d.keys() for d in expression_counts])
        totals = {k: 0.0 for k in keys}
        for d in expression_counts:
            for k in keys:
                totals[k] += float(d.get(k, 0.0))
        probs = np.array([totals[k] for k in keys], dtype=float)
        if probs.sum() > 0:
            probs = probs / probs.sum()
            entropy = -np.sum(probs * np.log(probs + 1e-9))
            max_entropy = np.log(len(keys) + 1e-9)
            variety = float(entropy / (max_entropy + 1e-9))

    # Normalize to 0..10
    eye_contact_score = _normalize_score(eye_contact_ratio, 0.0, 1.0)
    expression_score = _normalize_score(variety, 0.0, 1.0)
    posture_score = _normalize_score(posture_stability, 0.0, 1.0)
    # confidence/engagement heuristics
    confidence_score = round((eye_contact_score * 0.5 + posture_score * 0.5), 2)
    engagement_score = round((eye_contact_score * 0.6 + expression_score * 0.4), 2)

    feedback: List[str] = []
    if eye_contact_score < 6.0:
        feedback.append("Maintain steadier eye contact with the camera.")
    if expression_score < 6.0:
        feedback.append("Use a broader range of natural facial expressions.")
    if posture_score < 6.0:
        feedback.append("Keep your shoulders level and posture steady.")
    if not feedback:
        feedback.append("Good presence and visual engagement. Keep it up!")

    result = {
        "visual_analysis": {
            "confidence_score": confidence_score,
            "eye_contact_score": eye_contact_score,
            "expression_score": expression_score,
            "posture_score": posture_score,
            "engagement_score": engagement_score,
        },
        "feedback": feedback,
    }
    return result


