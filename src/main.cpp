#include <Arduino.h>
#include <WiFi.h>
#include <WiFiUdp.h>

const char* ssid = "Aaron";
const char* password = "password";

WiFiServer server(5000);
WiFiClient client;

WiFiUDP udp;

const int UDP_PORT = 5001;
const int TCP_PORT = 5000;

char incomingPacket[255];

/*
M1 = L
M2 = R
M3 = F
M4 = B
M5 = D
M6 = U
*/

const uint8_t L_STEP = 4;
const uint8_t L_DIR = 3;
const uint8_t R_STEP = 6;
const uint8_t R_DIR = 5;
const uint8_t F_STEP = 10;
const uint8_t F_DIR = 9;
const uint8_t B_STEP = 21;
const uint8_t B_DIR = 14;
const uint8_t D_STEP = 48;
const uint8_t D_DIR = 47;
const uint8_t U_STEP = 1;
const uint8_t U_DIR = 2;

const u_int8_t EN = 11;

void initPins();
void rotateMotors90(uint8_t step, uint8_t dir, bool clockwise);
void rotateMotors180(uint8_t step);

void parseSteps(String solution);
void executeMove(const String& move);
void checkDiscovery();

void setup() {
  initPins();
  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED){
    delay(500);
  }

  server.begin(TCP_PORT);

  udp.begin(UDP_PORT);
}

void loop() {

  checkDiscovery();

  if (!client || !client.connected()){

    client = server.available();

    return;
  }
  
  if (client.available()) {
    String msg = client.readStringUntil('\n');


    //digitalWrite(EN, HIGH);
    parseSteps(msg);
  }
}

void initPins() {
  pinMode(EN, OUTPUT);
  digitalWrite(EN, LOW);

  pinMode(L_STEP, OUTPUT);
  pinMode(L_DIR, OUTPUT);
  pinMode(R_STEP, OUTPUT);
  pinMode(R_DIR, OUTPUT);
  pinMode(F_STEP, OUTPUT);
  pinMode(F_DIR, OUTPUT);
  pinMode(B_STEP, OUTPUT);
  pinMode(B_DIR, OUTPUT);
  pinMode(D_STEP, OUTPUT);
  pinMode(D_DIR, OUTPUT);
  pinMode(U_STEP, OUTPUT);
  pinMode(U_DIR, OUTPUT);
}

void checkDiscovery()
{
    int packetSize = udp.parsePacket();

    if (packetSize)
    {
        int len = udp.read(incomingPacket, 255);

        if (len > 0)
        {
            incomingPacket[len] = '\0';
        }

        Serial.print("UDP received: ");
        Serial.println(incomingPacket);

        if (String(incomingPacket) == "DISCOVER_CUBESOLVER")
        {
            String response = "CUBESOLVER:" + WiFi.localIP().toString();

            udp.beginPacket(
                udp.remoteIP(),
                udp.remotePort()
            );

            udp.print(response);

            udp.endPacket();

            Serial.println("Discovery response sent");
        }
    }
}

void parseSteps(String solution){
  digitalWrite(EN, HIGH);
  delayMicroseconds(2000000);
  while (solution.length() > 0)
  {
      int space = solution.indexOf(' ');

      String move;

      if (space == -1)
      {
          // Last move
          move = solution;
          solution = "";
      }
      else
      {
          move = solution.substring(0, space);
          solution = solution.substring(space + 1);
      }
      client.println(move);
      executeMove(move);
  }
  digitalWrite(EN, LOW);
}

void executeMove(const String& move)
{
    char face = move[0];

    bool prime = move.indexOf('\'') != -1;
    bool twice = move.indexOf('2') != -1;

    uint8_t motor;
    uint8_t dir;
    switch (face) {
      case 'L':
        motor = L_STEP;
        dir = L_DIR;
        break;
      case 'R':
        motor = R_STEP;
        dir = R_DIR;
        break;
      case 'F':
        motor = F_STEP;
        dir = F_DIR;
        break;
      case 'B':
        motor = B_STEP;
        dir = B_DIR;
        break;
      case 'U':
        motor = U_STEP;
        dir = U_DIR;
        break;
      case 'D':
        motor = D_STEP;
        dir = D_DIR;
        break;
      default:
        motor = D_STEP;
        dir = D_DIR;
    }
    delayMicroseconds(2000);
    if (twice){
      rotateMotors180(motor);
    } else {
      rotateMotors90(motor, dir, prime);
    }
}

void rotateMotors90(uint8_t step, uint8_t dir, bool clockwise){
  if (clockwise){
    digitalWrite(dir, HIGH);
  } else {
    digitalWrite(dir, LOW);
  }

  for (volatile int i = 0; i < 50; i++){
    digitalWrite(step, HIGH);
    delayMicroseconds(2000);
    digitalWrite(step, LOW);
    delayMicroseconds(2000);
  }
}

void rotateMotors180(uint8_t step){
  for (volatile int i = 0; i < 100; i++){
    digitalWrite(step, HIGH);
    delayMicroseconds(2000);
    digitalWrite(step, LOW);
    delayMicroseconds(2000);
  }
}