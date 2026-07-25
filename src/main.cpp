#include <Arduino.h>
#include <WiFi.h>
#include <WiFiUdp.h>
#include <HTTPClient.h>
#include <ESPNexUpload.h>

#define NEXTION_RX 18   // ESP32 receives from Nextion TX
#define NEXTION_TX 17   // ESP32 transmits to Nextion RX

const char* ssid = "Aaron";
const char* password = "password";

WiFiServer server(5000);
WiFiClient client;

WiFiUDP udp;

const int UDP_PORT = 5001;
const int TCP_PORT = 5000;

char incomingPacket[255];

HardwareSerial displaySerial(1);
ESPNexUpload nextion(9600);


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

uint32_t startTime;
bool timerRunning = false;

void initPins();
void rotateMotors90(uint8_t step, uint8_t dir, bool clockwise);
void rotateMotors180(uint8_t step);

void parseSteps(String solution);
void executeMove(const String& move);
void checkDiscovery();
void updateDisplay();
void updateNextionText(const char* component, const char* value);
void startTimer();

void setup() {
  initPins();
  displaySerial.begin(9600, SERIAL_8N1, NEXTION_RX, NEXTION_TX);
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
    String cmd = client.readStringUntil(':');
    String data = client.readStringUntil('\n');

    cmd.trim();

    if (cmd == "DISP"){
      updateDisplay();
      client.println("Updated");
      return;
    } else {
      client.println("Starting Solve:...");
      parseSteps(data);
      client.println("done");
    }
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

        if (String(incomingPacket) == "DISCOVER_CUBESOLVER")
        {
            String response = "CUBESOLVER:" + WiFi.localIP().toString();

            udp.beginPacket(
                udp.remoteIP(),
                udp.remotePort()
            );

            udp.print(response);
            udp.endPacket();
        }
    }
}

void parseSteps(String solution){
  digitalWrite(EN, HIGH);
  delayMicroseconds(2000000);
  startTimer();
  client.println(solution.length());
  while (solution.length() > 0)
  {
    
    if(timerRunning)
    {
        uint32_t elapsed = millis() - startTime;

        uint32_t seconds = elapsed / 1000;
        uint32_t hundredths = (elapsed % 1000) / 10;

        char buffer[10];

        updateNextionText("tTimer", );
    }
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

void updateDisplay()
{
  // displaySerial.print("connect");
  // displaySerial.write(0xFF);
  // displaySerial.write(0xFF);
  // displaySerial.write(0xFF);



    HTTPClient http;
    IPAddress client_ip = client.remoteIP();

    http.begin("http://" + client_ip.toString() + ":8000/display.tft");

    int code = http.GET();

    if (code != HTTP_CODE_OK) {
        client.printf("HTTP Error: %d\n", code);
        return;
    }
    bool result = nextion.prepareUpload(http.getSize());
    WiFiClient *stream = http.getStreamPtr();
    client.println("Starting upload...");
    client.println(http.getSize());
    if (nextion.upload(*stream)) {
        client.println("Upload successful!");
    } else {
        client.println("Upload failed.");
    }

    http.end();
}


void updateNextionText(const char* component, const char* value)
{    client.println("display updated");
    String command = String(component) + ".txt=\"" + String(value) + "\"";
    nextion.sendCommand(command.c_str());

}

void startTimer()
{
    client.println("Starting Timer");
    startTime = millis();
    timerRunning = true;
}