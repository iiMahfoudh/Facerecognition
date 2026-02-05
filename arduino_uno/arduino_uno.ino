const int PIR_PIN = 2;
const int BUZZER_PIN = 8;
const int ALERT_LAMP_PIN = 9;
const int ALLOW_LAMP_PIN = 10;

const unsigned long MOTION_COOLDOWN_MS = 2000;
unsigned long last_motion_time = 0;

void setup() {
  pinMode(PIR_PIN, INPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(ALERT_LAMP_PIN, OUTPUT);
  pinMode(ALLOW_LAMP_PIN, OUTPUT);

  digitalWrite(BUZZER_PIN, LOW);
  digitalWrite(ALERT_LAMP_PIN, LOW);
  digitalWrite(ALLOW_LAMP_PIN, LOW);

  Serial.begin(115200);
  Serial.println("UNO ready");
}

void loop() {
  handle_motion();
  handle_serial();
}

void handle_motion() {
  int motion = digitalRead(PIR_PIN);
  unsigned long now = millis();

  if (motion == HIGH && (now - last_motion_time) > MOTION_COOLDOWN_MS) {
    last_motion_time = now;
    Serial.println("MOTION");
  }
}

void handle_serial() {
  if (!Serial.available()) {
    return;
  }

  String command = Serial.readStringUntil('\n');
  command.trim();

  if (command == "ALLOW") {
    set_allow();
  } else if (command == "ALERT") {
    set_alert();
  } else if (command == "CLEAR") {
    clear_outputs();
  }
}

void set_allow() {
  digitalWrite(ALERT_LAMP_PIN, LOW);
  digitalWrite(BUZZER_PIN, LOW);
  digitalWrite(ALLOW_LAMP_PIN, HIGH);
}

void set_alert() {
  digitalWrite(ALLOW_LAMP_PIN, LOW);
  digitalWrite(ALERT_LAMP_PIN, HIGH);
  digitalWrite(BUZZER_PIN, HIGH);
}

void clear_outputs() {
  digitalWrite(ALERT_LAMP_PIN, LOW);
  digitalWrite(BUZZER_PIN, LOW);
  digitalWrite(ALLOW_LAMP_PIN, LOW);
}
