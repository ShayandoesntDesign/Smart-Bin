#include <Arduino.h>
#include "config.h"

enum State { IDLE, MOVING, COMPLETE, FAULT, ESTOP };
enum Fault { NO_FAULT, BAD_DEST, ESTOP_TRIPPED, BIN_FULL, MOVE_TIMEOUT, SENSOR_CONFLICT, STEP_LIMIT };
State state=IDLE; Fault fault=NO_FAULT;
String rx, lastId, lastAck;
int target=0; unsigned long started=0, stableAt=0, op=0, steps=0;
bool estopOK=false;

const char* stateText(){ switch(state){case IDLE:return "IDLE";case MOVING:return "MOVING";case COMPLETE:return "COMPLETE";case FAULT:return "FAULT";case ESTOP:return "ESTOP";}return "?"; }
const char* faultText(){ switch(fault){case NO_FAULT:return "NONE";case BAD_DEST:return "INVALID_DEST";case ESTOP_TRIPPED:return "ESTOP_ACTIVE";case BIN_FULL:return "COMPARTMENT_FULL";case MOVE_TIMEOUT:return "MOVE_TIMEOUT";case SENSOR_CONFLICT:return "POSITION_CONFLICT";case STEP_LIMIT:return "STEP_LIMIT";}return "INTERNAL"; }
void disableDriver(){ digitalWrite(Pins::DRIVER_ENABLE,HIGH); digitalWrite(Pins::STEP,LOW); }
void sendLine(String s){ Serial.println(s); }
bool pos(int i){return digitalRead(Pins::POSITION[i])==LOW;}
bool full(int i){return digitalRead(Pins::COMPARTMENT_FULL[i])==LOW;}
int countPos(){int n=0;for(int i=0;i<4;i++)if(pos(i))n++;return n;}
int currentPos(){for(int i=0;i<4;i++)if(pos(i))return i+1;return 0;}
void trip(Fault f){disableDriver();fault=f;state=(f==ESTOP_TRIPPED)?ESTOP:FAULT;sendLine("EVENT,FAULT,"+String(faultText())+",OP="+String(op));}
void status(){sendLine("STATUS,STATE="+String(stateText())+",POS="+String(currentPos())+",ESTOP="+String(estopOK?"OK":"TRIPPED")+",FAULT="+String(faultText())+",OP="+String(op));}
void acknowledge(String id,String result){lastId=id;lastAck="ACK,"+id+","+result;sendLine(lastAck);}
void sortTo(int d,String id){
  if(id==lastId && lastAck.length()){sendLine(lastAck);return;}
  if(d<1||d>4){acknowledge(id,"ERR,INVALID_DEST");return;}
  if(!estopOK){acknowledge(id,"ERR,ESTOP_ACTIVE");return;}
  if(state==MOVING){acknowledge(id,"ERR,BUSY");return;}
  if(full(d-1)){acknowledge(id,"ERR,COMPARTMENT_FULL");return;}
  if(countPos()>1){trip(SENSOR_CONFLICT);acknowledge(id,"ERR,POSITION_CONFLICT");return;}
  op++;target=d;fault=NO_FAULT;
  if(currentPos()==d){state=COMPLETE;acknowledge(id,"ACCEPTED,OP="+String(op));sendLine("DONE,OP="+String(op)+",DEST="+String(d)+",POS="+String(d));return;}
  state=MOVING;started=millis();stableAt=0;steps=0;
  bool dir=(currentPos()==0)?false:(d>currentPos());
  digitalWrite(Pins::DIR,dir^Motion::DIR_INVERTED);digitalWrite(Pins::DRIVER_ENABLE,LOW);
  acknowledge(id,"ACCEPTED,OP="+String(op));sendLine("EVENT,START,OP="+String(op)+",DEST="+String(d));
}
void command(String s){
  s.trim();if(!s.length())return;
  if(s=="STATUS"){status();return;}
  if(s=="STOP"){disableDriver();if(state==MOVING)trip(MOVE_TIMEOUT);else state=IDLE;sendLine("STOPPED");return;}
  if(s=="RESET"){if(!estopOK){sendLine("ERR,ESTOP_ACTIVE");return;}disableDriver();state=IDLE;fault=NO_FAULT;target=0;sendLine("RESET,OK");status();return;}
  if(s.startsWith("SORT,")){
    int c=s.indexOf(','), c2=s.indexOf(',',c+1);
    int d=s.substring(c+1,c2<0?s.length():c2).toInt();
    String id=(c2<0)?("legacy-"+String(millis())):s.substring(c2+1);
    sortTo(d,id);return;
  }
  sendLine("ERR,INVALID_COMMAND");
}
void setup(){
  Serial.begin(Protocol::BAUD);
  pinMode(Pins::STEP,OUTPUT);pinMode(Pins::DIR,OUTPUT);pinMode(Pins::DRIVER_ENABLE,OUTPUT);
  pinMode(Pins::ESTOP_OK,INPUT_PULLDOWN);pinMode(Pins::STATUS_LED,OUTPUT);
  for(int i=0;i<4;i++){pinMode(Pins::POSITION[i],INPUT_PULLUP);pinMode(Pins::COMPARTMENT_FULL[i],INPUT_PULLUP);}
  pinMode(Pins::WASTE_PRESENT,INPUT_PULLUP);disableDriver();
  estopOK=digitalRead(Pins::ESTOP_OK)==HIGH;sendLine("READY,KAILABD_CTRL,PROTO=1");
  if(!estopOK)trip(ESTOP_TRIPPED);
}
void loop(){
  while(Serial.available()){
    char c=(char)Serial.read();
    if(c=='\n'){command(rx);rx="";}
    else if(c!='\r'){if(rx.length()<Protocol::MAX_LINE)rx+=c;else{rx="";sendLine("ERR,LINE_TOO_LONG");}}
  }
  estopOK=digitalRead(Pins::ESTOP_OK)==HIGH;
  if(!estopOK){if(state!=ESTOP)trip(ESTOP_TRIPPED);}
  else if(state==MOVING){
    if(millis()-started>Motion::MOVE_TIMEOUT_MS)trip(MOVE_TIMEOUT);
    else if(steps>=Motion::MAX_STEPS_PER_MOVE)trip(STEP_LIMIT);
    else if(countPos()>1)trip(SENSOR_CONFLICT);
    else if(pos(target-1)){
      if(!stableAt)stableAt=millis();
      if(millis()-stableAt>=Motion::SENSOR_STABLE_MS){disableDriver();state=COMPLETE;sendLine("DONE,OP="+String(op)+",DEST="+String(target)+",POS="+String(target));}
    }else{
      stableAt=0;digitalWrite(Pins::STEP,HIGH);delayMicroseconds(Motion::STEP_PULSE_US);
      digitalWrite(Pins::STEP,LOW);delayMicroseconds(Motion::STEP_PULSE_US);steps++;
    }
  }
  digitalWrite(Pins::STATUS_LED,(state==FAULT||state==ESTOP)?((millis()/150)%2):(state==MOVING));
  delay(1);
}
