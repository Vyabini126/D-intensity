import cv2
import mediapipe as mp
import numpy as np
import math
import csv
import os

# Initialize mediapipe Pose and Face Detection
mp_pose = mp.solutions.pose
mp_face_detection = mp.solutions.face_detection
mp_drawing = mp.solutions.drawing_utils

# List of appreciation quotes for different milestones
milestone_quotes = {
    10: "Fantastic! You reached 10!",
    20: "Amazing! 20 reps completed!",
    30: "You're unstoppable! 30 reps!",
    40: "Incredible! 40 reps!",
    50: "Half-century! 50 reps!",
    60: "Superb! 60 reps!",
    70: "Outstanding! 70 reps!",
    80: "Impressive! 80 reps!",
    90: "You're a legend! 90 reps!",
    100: "Centurion! 100 reps!"
}

# Function to calculate the angle between three points
def calculate_angle(shoulder, elbow, wrist):
    shoulder = (shoulder.x, shoulder.y)
    elbow = (elbow.x, elbow.y)
    wrist = (wrist.x, wrist.y)

    vector1 = (elbow[0] - shoulder[0], elbow[1] - shoulder[1])
    vector2 = (wrist[0] - elbow[0], wrist[1] - elbow[1])

    dot_product = (vector1[0] * vector2[0] + vector1[1] * vector2[1])
    magnitude1 = math.sqrt(vector1[0]**2 + vector1[1]**2)
    magnitude2 = math.sqrt(vector2[0]**2 + vector2[1]**2)

    cos_theta = dot_product / (magnitude1 * magnitude2)
    cos_theta = max(-1.0, min(1.0, cos_theta))
    angle_radians = math.acos(cos_theta)
    angle_degrees = math.degrees(angle_radians)

    return angle_degrees

# Filepath to store data
data_file = 'workout_data.csv'

# Initialize counters and flags
frame_count = 0
movement_count = 0
arm_bent = False
prev_face_location = None
quote_displayed = False
quote = ""

# Initialize video capture
cap = cv2.VideoCapture(0)

# Create a named window for the video feed and set it to fullscreen
cv2.namedWindow('Pose Detection', cv2.WND_PROP_FULLSCREEN)
cv2.setWindowProperty('Pose Detection', cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

# Check if the CSV file exists; if not, create it and write the header
if not os.path.exists(data_file):
    with open(data_file, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['Frame', 'Movement Count', 'Quote'])

with mp_pose.Pose() as pose, mp_face_detection.FaceDetection() as face_detection:
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.resize(frame, (640, 480))
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = pose.process(image)
        face_results = face_detection.process(image)

        image_width = 640
        image_height = 480

        if face_results.detections:
            face = face_results.detections[0].location_data.relative_bounding_box
            face_location = (face.xmin, face.ymin, face.width, face.height)

            if prev_face_location:
                face_distance = np.linalg.norm(np.array(prev_face_location) - np.array(face_location))
                if face_distance > 0.1:
                    movement_count = 0
                    quote_displayed = False
                    print("Face changed, reset count")

            prev_face_location = face_location

        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark

            left_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value]
            left_elbow = landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value]
            left_wrist = landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value]

            shoulder_pixel = tuple(np.multiply((left_shoulder.x, left_shoulder.y), [image_width, image_height]).astype(int))
            elbow_pixel = tuple(np.multiply((left_elbow.x, left_elbow.y), [image_width, image_height]).astype(int))
            wrist_pixel = tuple(np.multiply((left_wrist.x, left_wrist.y), [image_width, image_height]).astype(int))

            angle = calculate_angle(left_shoulder, left_elbow, left_wrist)
            frame_count += 1
            print(f"Frame {frame_count}: Left Elbow Angle: {angle:.2f} degrees")

            if angle < 90 and not arm_bent:
                arm_bent = True
            if angle > 160 and arm_bent:
                arm_bent = False
                movement_count += 1
                print("Movement Count:", movement_count)
                
                if movement_count in milestone_quotes:
                    quote = milestone_quotes[movement_count]
                    quote_displayed = True
                else:
                    quote_displayed = False

                # Store the data in the CSV file
                with open(data_file, mode='a', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerow([frame_count, movement_count, quote if quote_displayed else ""])

            mp_drawing.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
            cv2.circle(frame, elbow_pixel, 5, (0, 255, 0), -1)
            cv2.circle(frame, shoulder_pixel, 5, (255, 0, 0), -1)
            cv2.circle(frame, wrist_pixel, 5, (0, 0, 255), -1)

            cv2.putText(frame, f'Frame: {frame_count}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)
            cv2.putText(frame, f'Angle: {angle:.2f}', (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)
            cv2.putText(frame, f'Count: {movement_count}', (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)

            if quote_displayed:
                cv2.putText(frame, quote, (int(image_width/6), int(image_height/2)), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3, cv2.LINE_AA)

        cv2.imshow('Pose Detection', frame)

        if cv2.waitKey(10) & 0xFF == ord('q'):
            break

cap.release()
cv2.destroyAllWindows()
