# VisionAttend AI — Application Configuration

# Students marked after this time are recorded as "Late"
LATE_CUTOFF_HOUR = 9
LATE_CUTOFF_MINUTE = 30

# Minimum attendance percentage before a student is flagged at-risk
ATTENDANCE_THRESHOLD = 75.0

# Face match confidence threshold (lower distance = higher confidence)
FACE_MATCH_TOLERANCE = 0.55

# AI settings are loaded from environment via ai.config.settings
# See .env.example for AI_PROVIDER, GOOGLE_API_KEY, etc.
