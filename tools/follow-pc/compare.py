"""Compare an applied Wii port with the pure functions at its upstream PC commit, under UBSan."""
from pathlib import Path
import subprocess as sp,sys,tempfile
src=Path(sys.argv[1]).resolve()
code=src/'game-code/PPOnline'
def cut(path,start,stop=None):
    x=(src/path).read_text()
    i=x.index(start)
    return x[i:x.index(stop,i) if stop else x.index('\n};',i)+3]+'\n'
h='core/include/BrawlOnline/Online/'
c='core/src/Online/'
pc='''#include <algorithm>
#include <array>
#include <vector>
#include <optional>
#include <string>
#include <cstdint>
#include <cmath>
#include <cstdio>
#include <cassert>
#include <cstring>
#include "wii/set_steps.h"
namespace pc {
using u8=uint8_t; using u16=uint16_t; using u32=uint32_t; using s32=int32_t; using s64=int64_t;
constexpr int MAX_PORTS=4,NUM_TEAMS=3,NO_TEAM=255;
'''
pc+=cut(h+'SetFormat.h','enum class StepType','// The steps of ')
pc+=cut(c+'SetFormat.cpp','int FirstStriker(','\nnamespace\n{')
pc+=cut(h+'GameSetup.h','struct PortEnd\n{')+cut(h+'GameSetup.h','struct Outcome\n{')
pc+=cut(c+'GameSetup.cpp','Outcome DecideOutcome(', 'int StagePickPort(')
pc+='}\n'
pc+=r'''
using B=unsigned char;
int main() {
 unsigned stageCount=0,teamCount=0,duels=0,wire=0,negative=0;
 const B chars[]={0x10,0x11,0x18,0x04};
 for(unsigned roster=0;roster<272;roster++) for(unsigned mask=0;mask<8;mask++) for(unsigned scenario=0;scenario<32;scenario++) {
    int members=roster<16?1:2;
    B kinds[2][2]={};
    std::array<std::vector<B>,2> sides;
    for(int side=0;side<2;side++) for(int k=0;k<members;k++){
        kinds[side][k]=chars[((roster<16?roster:roster-16)>>(2*(side*members+k)))&3];
        sides[side].push_back(kinds[side][k]);
    }
    pc::Format f; wii::Format g{};
    f.mk_clause=g.mkClause=mask&1; f.ics_clause=g.icsClause=mask&2; f.mk_ics_strikes=g.mkIcsStrikes=mask&4;
    f.first_striker_bits=g.firstStriker=(scenario&1)?~0u:0u;
    f.starters={1,B((scenario&2)?2:3),4,5,6};
    f.counterpicks={6,1,2,3,4,7,8};
    f.bans=g.bans=(scenario>>1)%4;
    f.dsr=g.dsr=(scenario&4);
    for(auto s:f.starters) g.starters.add(s);
    for(auto s:f.counterpicks) g.counterpicks.add(s);
    for(auto s:f.strikes) g.strikes[g.strikeCount++]=s;
    auto ca=pc::CharacterClauses(f,sides);auto cb=wii::characterClauses(g,kinds,members);
    assert(ca.free_picker==cb.freePicker && ca.fd_side==cb.fdSide);
    pc::SetState a;wii::SetState b{};
    unsigned game=(scenario>>3)+1;
    a.last_winner=b.lastWinner=game==1?255:game==4?254:game-2;
    a.wins[0]=a.wins[1]=b.wins[0]=b.wins[1]=1;
    a.last_win_stage[0]=b.lastWinStage[0]=2;
    a.last_win_stage[1]=b.lastWinStage[1]=1;
    wii::Actions actions[2]={};std::vector<B> p[2];
    for(int i=0;;i++) {
        assert(i<10);
        auto u=pc::EvaluateSteps(f,a,game,{&p[0],&p[1]},ca);wii::Steps v;
        wii::evaluateSteps(g,b,game,actions,cb,v);
        assert(u.striking==v.striking && u.step_idx==v.step && u.stage==v.stage && u.left==v.left);
        assert(u.steps.size()==v.stepCount && u.remaining.size()==v.remaining.count && std::equal(u.remaining.begin(),u.remaining.end(),v.remaining.id));
        for(int j=0;j<v.stepCount;j++){
           auto x=u.steps[j]; auto y=v.steps[j];
           assert(x.count==y.count && x.player==y.player && x.seconds==y.seconds && B(x.type)==y.type);
        }
        if(v.step<0) {assert(v.stage!=0xffff); break;}
        int side=u.steps[v.step].player;B stage=u.remaining[(scenario+i)%u.remaining.size()];
        assert(!wii::applyPress(g,b,game,1-side,{B(v.step),stage},actions,cb));
        assert(!wii::applyPress(g,b,game,side,{B(v.step),0},actions,cb));
        assert(wii::applyPress(g,b,game,side,{B(v.step),stage},actions,cb));
        p[side].push_back(stage);
    }
    stageCount++;
 }
 printf("PASS %u complete stage-selection sequences vs PC CharacterClauses and EvaluateSteps\n",stageCount);
 for(int layout=0;layout<6;layout++) for(unsigned present=1;present<16;present++) for(unsigned over=0;over<16;over++) for(unsigned state=0;state<81;state++) {
    if((over&present)!=over || __builtin_popcount(present)<3) continue;
    wii::PortEnd w[4]={};std::array<pc::PortEnd,4> p{};
    int digits=state;
    for(unsigned i=0;i<4;i++) {
        auto& x=w[i]; auto& y=p[i]; int s=digits%3;digits/=3;
        x.present=y.present=present>>i&1;
        x.team=y.team=layout==0?255:layout==1?i%2:layout==2?i/2:layout==3?i%3:layout==4?i==0:i>=3;
        x.overLimit=y.over_ledge_grabs=over>>i&1;
        x.stocks=y.stocks=s; x.damage=y.damage=s?float((state+i)%3)*12.5f:0;
        x.out=y.out=s?0:i+1;
    }
    auto a=pc::DecideOutcome(layout!=0,p); auto b=wii::decideOutcome(layout!=0,w);
    assert(a.winner==b.winner && a.pickers==b.pickers && std::equal(a.place.begin(),a.place.end(),b.place));teamCount++;
 }
 printf("PASS %u team and FFA results vs PC DecideOutcome\n",teamCount);
 for(int a=0;a<4;a++)for(int b=a+1;b<4;b++) for(int sa=-1;sa<=4;sa++)for(int sb=-1;sb<=4;sb++)for(int oa=0;oa<2;oa++)for(int ob=0;ob<2;ob++)for(int da=0;da<3;da++) for(int db=0;db<3;db++) for(int score=0;score<4;score++){
    wii::PortEnd ps[4]={}; auto& x=ps[a];auto& y=ps[b];
    x.stocks=sa;y.stocks=sb;x.damage=da;y.damage=db;x.overLimit=oa;y.overLimit=ob;
    int pa=x.scorePlace=score?1+(score==2):0,pb=y.scorePlace=score?1+(score==1):0;
    auto r=wii::decideDuel(a,b,ps);
    int winner=oa!=ob?(oa?b:a):pa&&pb&&pa!=pb?(pa<pb?a:b):sa!=sb?(sa>sb?a:b):sa<=0?254:da!=db?(da<db?a:b):254;
    assert(r.winner==winner && r.pickers==(winner==254?((1<<a)|(1<<b)):1<<(winner==a?b:a)));duels++;
 }
 printf("PASS %u two-player results vs PC tiebreak order\n",duels);
 for(int v=0;v<256;v++) for(int flags=0;flags<8;flags++){
    char buf[4096];
    int n=snprintf(buf,sizeof buf,R"({"type":"get-ticket-resp","matchId":"private","players":[{"uid":"a","isLocalPlayer":true,"port":1,"ipAddress":"127.0.0.1:43323"},{"uid":"b","port":2,"ipAddress":"127.0.0.1:43324"}],"mkIcsStrikes":%s,"rules":{"ledgeGrabLimit":%d,"icsFdClause":%s,"mkStageClause":%s},"set":{"bestOf":3,"firstStrikerBits":1,"game":1,"strikeEveryGame":false,"dsr":true,"strikes":[1,2,1],"bans":2,"lastWinner":255,"lastWinStage":[65535,65535],"starters":[1,2,3,4,5],"counterpicks":[1,2,3,4,5,6],"sides":[0,1],"wins":[0,0]}})",flags&4?"true":"false",v,flags&2?"true":"false",flags&1?"true":"false");
    wii::GameTicket ticket{};
    assert(wii::readGameTicket(buf,n,wii::SearchRoom,"a",ticket)==wii::TicketMatched);
    auto& f=ticket.set.format;
    assert(ticket.set.on && f.mkClause==bool(flags&1) && f.icsClause==bool(flags&2) && f.mkIcsStrikes==bool(flags&4));
    assert(ticket.rules.ledgeGrabLimit==v && wii::checkRules(ticket.rules));
    wii::JsonOut o(buf,sizeof buf);o.open('{').key("rules");wii::writeRules(o,ticket.rules);o.close('}');assert(o.ok());
    wii::Json j;wii::MatchRules r;
    assert(wii::parseJson(buf,o.n,j) && !wii::readRules(j,r) && r.equals(ticket.rules));
    wire++;
 }
 for(auto s:{R"("ledgeGrabLimit":-1)",R"("ledgeGrabLimit":256)",R"("ledgeGrabLimit":1.5)",R"("ledgeGrabLimit":true)",R"("icsFdClause":1)",R"("icsFdClause":"false")",R"("futureRule":0)"}) {
    auto t=std::string("{\"rules\":{")+s+"}}";
    wii::Json j; wii::MatchRules r;
    assert(wii::parseJson(t.data(),t.size(),j) && wii::readRules(j,r) && !r.valid());negative++;
 }
 printf("PASS %u full matchmaking tickets with rule round trips, %u invalid rule sets refused\n",wire,negative);
 printf("TOTAL %u\n",stageCount+teamCount+duels+wire+negative);
}
'''
with tempfile.TemporaryDirectory() as w:
    test=Path(w)/'compare.cpp'
    test.write_text(pc)
    sp.run(['g++','-std=c++20','-O1','-fsanitize=undefined','-fno-sanitize-recover=all',f'-I{code}/include',str(test),*[str(code/f'source/wii/{name}.cpp') for name in ('set_steps','game_ticket','rules','json')],'-o',w+'/test'],check=True)
    sp.run(['stdbuf','-oL',w+'/test'],check=True)
