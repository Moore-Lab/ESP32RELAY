
#include <Arduino.h>

#ifdef WT32_ETH01
#include <ETH.h>
#include <WiFiServer.h>
#endif

// ── Relay GPIO pins ──
#define RELAY1_PIN  32
#define RELAY2_PIN  33

#ifdef WT32_ETH01
// ── WT32-ETH01 Ethernet configuration ──
#define ETH_CLK_MODE    ETH_CLOCK_GPIO0_IN
#define ETH_POWER_PIN   16
#define ETH_TYPE        ETH_PHY_LAN8720
#define ETH_ADDR        1
#define ETH_MDC_PIN     23
#define ETH_MDIO_PIN    18
#define TCP_PORT 3000
static bool eth_connected = false;
WiFiServer server(TCP_PORT);
#endif

void handleCommandStr(String cmd, Print &out) {
  cmd.trim();
  cmd.toUpperCase();
  if (cmd == "RELAY1 ON") {
    digitalWrite(RELAY1_PIN, HIGH);
    out.println("OK RELAY1 ON");
  } else if (cmd == "RELAY1 OFF") {
    digitalWrite(RELAY1_PIN, LOW);
    out.println("OK RELAY1 OFF");
  } else if (cmd == "RELAY2 ON") {
    digitalWrite(RELAY2_PIN, HIGH);
    out.println("OK RELAY2 ON");
  } else if (cmd == "RELAY2 OFF") {
    digitalWrite(RELAY2_PIN, LOW);
    out.println("OK RELAY2 OFF");
  } else if (cmd == "STATUS") {
    out.print("RELAY1=");
    out.println(digitalRead(RELAY1_PIN) ? "ON" : "OFF");
    out.print("RELAY2=");
    out.println(digitalRead(RELAY2_PIN) ? "ON" : "OFF");
  } else {
    out.println("ERR unknown command");
    out.println("Commands: RELAY1 ON|OFF, RELAY2 ON|OFF, STATUS");
  }
}

#ifdef WT32_ETH01
void onEthEvent(WiFiEvent_t event) {
  switch (event) {
    case ARDUINO_EVENT_ETH_START:
      Serial.println("ETH started");
      ETH.setHostname("esp32-relay");
      break;
    case ARDUINO_EVENT_ETH_CONNECTED:
      Serial.println("ETH link up");
      break;
    case ARDUINO_EVENT_ETH_GOT_IP:
      Serial.print("ETH IP: ");
      Serial.println(ETH.localIP());
      eth_connected = true;
      break;
    case ARDUINO_EVENT_ETH_DISCONNECTED:
      Serial.println("ETH link down");
      eth_connected = false;
      break;
    case ARDUINO_EVENT_ETH_STOP:
      Serial.println("ETH stopped");
      eth_connected = false;
      break;
    default:
      break;
  }
}
#endif

void setup() {
  Serial.begin(115200);
  pinMode(RELAY1_PIN, OUTPUT);
  pinMode(RELAY2_PIN, OUTPUT);
  digitalWrite(RELAY1_PIN, LOW);
  digitalWrite(RELAY2_PIN, LOW);

#ifdef WT32_ETH01
  WiFi.onEvent(onEthEvent);
  ETH.begin(ETH_ADDR, ETH_POWER_PIN, ETH_MDC_PIN, ETH_MDIO_PIN, ETH_TYPE, ETH_CLK_MODE);
  Serial.println("Waiting for Ethernet...");
  while (!eth_connected) {
    delay(100);
  }
  server.begin();
  Serial.print("TCP server listening on port ");
  Serial.println(TCP_PORT);
#else
  Serial.println("ESP32 Relay Controller (Serial mode)");
  Serial.println("Send commands: RELAY1 ON|OFF, RELAY2 ON|OFF, STATUS");
#endif
}

void loop() {
#ifdef WT32_ETH01
  WiFiClient client = server.available();
  if (client) {
    Serial.println("Client connected");
    client.println("ESP32 Relay Controller — send commands (RELAY1 ON/OFF, RELAY2 ON/OFF, STATUS)");
    while (client.connected()) {
      if (client.available()) {
        String line = client.readStringUntil('\n');
        handleCommandStr(line, client);
      }
    }
    Serial.println("Client disconnected");
  }
#else
  if (Serial.available()) {
    String line = Serial.readStringUntil('\n');
    handleCommandStr(line, Serial);
  }
#endif
}