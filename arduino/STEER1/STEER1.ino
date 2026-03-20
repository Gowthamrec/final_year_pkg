#include <Servo.h>

// ── Pin definitions ──
const int MOTOR_PWM_PIN = 5;
const int MOTOR_DIR_PIN = 3;
const int STEER_PIN     = 9;

// ── Limits ──
const int STEER_MIN  = 45;
const int STEER_MAX  = 135;
const int STEER_MID  = 90;
const int SPEED_MAX  = 200;
const unsigned long TIMEOUT_MS = 500;

Servo steerServo;
unsigned long lastReceived;

void setup() {
  Serial.begin(115200);

  pinMode(MOTOR_PWM_PIN, OUTPUT);
  pinMode(MOTOR_DIR_PIN, OUTPUT);

  steerServo.attach(STEER_PIN);
  steerServo.write(STEER_MID);

  lastReceived = millis();

  stopMotors();

  Serial.println("READY");
}

void loop() {
  if (Serial.available() > 0) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();

    if (cmd.length() > 0) {
      parseCommand(cmd);
      lastReceived = millis();
    }
  }

  if (millis() - lastReceived > TIMEOUT_MS) {
    stopMotors();
    steerServo.write(STEER_MID);
  }
}

void parseCommand(String cmd) {

  int sIdx = cmd.indexOf('S');
  int commaIdx = cmd.indexOf(',');
  int tIdx = cmd.indexOf('T');

  if (sIdx < 0 || commaIdx < 0 || tIdx < 0) return;

  int speedVal = cmd.substring(sIdx + 1, commaIdx).toInt();
  int steerVal = cmd.substring(tIdx + 1).toInt();

  // 🔥 Apply 60% scaling
  speedVal = speedVal * 0.6;

  // Debug
  Serial.print("Scaled Speed: ");
  Serial.print(speedVal);
  Serial.print(" Steer: ");
  Serial.println(steerVal);

  // Steering
  steerVal = constrain(steerVal, STEER_MIN, STEER_MAX);
  steerServo.write(steerVal);

  // Speed
  speedVal = constrain(speedVal, -SPEED_MAX, SPEED_MAX);

  if (speedVal == 0) {
    stopMotors();
  } 
  else if (speedVal > 0) {
    digitalWrite(MOTOR_DIR_PIN, HIGH);
    analogWrite(MOTOR_PWM_PIN, speedVal);
  } 
  else {
    digitalWrite(MOTOR_DIR_PIN, LOW);
    analogWrite(MOTOR_PWM_PIN, -speedVal);
  }
}

void stopMotors() {
  analogWrite(MOTOR_PWM_PIN, 0);
  digitalWrite(MOTOR_DIR_PIN, LOW);
}
