#include <Servo.h>

Servo myservo;
const int servoPin = 3;

void setup() {
  myservo.attach(servoPin);
  Serial.begin(9600);
  myservo.write(90);  // 90 = stop
}

void loop() {
  if (Serial.available()) {
    char command = Serial.read();

    if (command == 'a') {
      // Counterclockwise rotation
      myservo.write(0);   // below 90: counterclockwise
      delay(50);
      myservo.write(90);   // stop
    } else if (command == 'b') {
      // rotate clockwise
      myservo.write(180);  // above 90: clockwise
      delay(50);
      myservo.write(90);   // stop
    }
  }
}
