// Host tests for sign-in without a PC (signin_core.h). g++ -std=c++17 test_signin.cpp && ./a.out [qr-dir]
// With a directory argument it also writes QR matrices there for run_signin_qr.py (decode and compare).
#include <cassert>
#include <cstdio>
#include <cstring>
#include <string>
#include "signin_core.h"
using namespace signin;
// SHA-256 for the game key check only (the Wii uses mbedtls).
static void sha256(const unsigned char* p,unsigned n,unsigned char out[32]) {
    static const unsigned k[64]={0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
        0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,
        0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,
        0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,
        0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
        0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,
        0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
    unsigned h[8]={0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19};
    std::string m((const char*)p,n);
    m+='\x80';
    while(m.size()%64!=56) m+='\0';
    unsigned long long bits=(unsigned long long)n*8;
    for(int i=7;i>=0;--i) m+=char(bits>>(8*i));
    auto r=[](unsigned x,int s){ return (x>>s)|(x<<(32-s)); };
    for(size_t c=0;c<m.size();c+=64) {
        unsigned w[64];
        for(int i=0;i<16;++i) w[i]=(unsigned char)m[c+4*i]<<24|(unsigned char)m[c+4*i+1]<<16|(unsigned char)m[c+4*i+2]<<8|(unsigned char)m[c+4*i+3];
        for(int i=16;i<64;++i) w[i]=w[i-16]+(r(w[i-15],7)^r(w[i-15],18)^(w[i-15]>>3))+w[i-7]+(r(w[i-2],17)^r(w[i-2],19)^(w[i-2]>>10));
        unsigned a[8]; memcpy(a,h,32);
        for(int i=0;i<64;++i) {
            unsigned t1=a[7]+(r(a[4],6)^r(a[4],11)^r(a[4],25))+((a[4]&a[5])^(~a[4]&a[6]))+k[i]+w[i];
            unsigned t2=(r(a[0],2)^r(a[0],13)^r(a[0],22))+((a[0]&a[1])^(a[0]&a[2])^(a[1]&a[2]));
            memmove(a+1,a,28); a[4]+=t1; a[0]=t1+t2;
        }
        for(int i=0;i<8;++i) h[i]+=a[i];
    }
    for(int i=0;i<32;++i) out[i]=(unsigned char)(h[i/4]>>(24-8*(i%4)));
}
static void forms() {
    const char body[]="c=ab-c%2023&e=player%2Btest%40example.com&p=p%26ss+w%C3%B6rd%25";
    char v[64];
    assert(formField(body,strlen(body),"e",v,sizeof v) && !strcmp(v,"player+test@example.com"));
    assert(formField(body,strlen(body),"p",v,sizeof v) && !strcmp(v,"p&ss w\xc3\xb6rd%"));
    assert(formField(body,strlen(body),"c",v,sizeof v) && !strcmp(v,"ab-c 23"));
    assert(!formField(body,strlen(body),"x",v,sizeof v));
    assert(!formField(body,strlen(body),"p",v,8) && !v[0]);                 // longer than the buffer: nothing kept
    assert(!formField("p=%4",4,"p",v,sizeof v) && !v[0]);                   // cut escape
    assert(!formField("p=%zz",5,"p",v,sizeof v));
    assert(!formField("p=a%00b",7,"p",v,sizeof v));                         // no NUL inside a value
    assert(formField("pp=1&p=2",8,"p",v,sizeof v) && !strcmp(v,"2"));       // whole names only
    assert(formField("p=",2,"p",v,sizeof v) && !v[0]);
    // only the bytes given count (a body is not NUL-terminated on the wire)
    assert(formField("e=abc&p=zzz",5,"e",v,sizeof v) && !strcmp(v,"abc"));
    assert(!formField("e=abc&p=zzz",5,"p",v,sizeof v));
    puts("PASS: form fields");
}
static void codes() {
    unsigned char seed[32];
    for(int i=0;i<32;++i) seed[i]=(unsigned char)(i*37+11);
    char c[7];
    makeCode(seed,32,c);
    assert(strlen(c)==6);
    for(char x:std::string(c)) assert(strchr(codeAlphabet,x));
    std::string lower=c; for(auto& x:lower) x=char(tolower(x));
    assert(codeMatches(c,c) && codeMatches(lower.c_str(),c));
    std::string dashed=std::string(c,3)+"-"+(c+3);
    assert(codeMatches(dashed.c_str(),c));
    assert(codeMatches((std::string(" ")+c+" ").c_str(),c));
    std::string wrong=c; wrong[5]=wrong[5]=='A'?'B':'A';
    assert(!codeMatches(wrong.c_str(),c));
    assert(!codeMatches("",c) && !codeMatches(nullptr,c) && !codeMatches(c,""));
    assert(!codeMatches((std::string(c)+"A").c_str(),c));
    assert(!codeMatches(std::string(c,5).c_str(),c));
    assert(!codeMatches("ABCDEFABCDEFABCDEF",c));
    // never 0, O, 1, I or L on the TV
    for(const char* x="0O1IL";*x;++x) assert(!strchr(codeAlphabet,*x));
    puts("PASS: pairing code");
}
static void requests() {
    Request r;
    const char get[]="GET /?c=ABC123 HTTP/1.1\r\nHost: 192.168.1.20\r\n\r\n";
    assert(parseRequest(get,strlen(get),r,1024)==1 && !strcmp(r.method,"GET") && !strcmp(r.path,"/") && !strcmp(r.query,"c=ABC123") && r.head==strlen(get));
    assert(parseRequest(get,strlen(get)-2,r,1024)==0);                     // head not complete yet
    const char post[]="POST / HTTP/1.1\r\nHost: x\r\ncontent-LENGTH:  27\r\n\r\nc=ABC123&e=a%40b.c&p=secret";
    assert(parseRequest(post,strlen(post),r,1024)==1 && !strcmp(r.method,"POST") && r.length==27 && strlen(post)-r.head==27);
    const char nolen[]="POST / HTTP/1.1\r\nHost: x\r\n\r\n";
    assert(parseRequest(nolen,strlen(nolen),r,1024)==-1);
    const char big[]="POST / HTTP/1.1\r\nContent-Length: 5000\r\n\r\n";
    assert(parseRequest(big,strlen(big),r,1024)==-1);
    const char twice[]="POST / HTTP/1.1\r\nContent-Length: 5\r\nContent-Length: 7\r\n\r\n";
    assert(parseRequest(twice,strlen(twice),r,1024)==-1);
    const char huge[]="POST / HTTP/1.1\r\nContent-Length: 99999999999\r\n\r\n";
    assert(parseRequest(huge,strlen(huge),r,1024)==-1);
    assert(parseRequest("GARBAGE\r\n\r\n",11,r,1024)==-1);
    assert(parseRequest("GET relative HTTP/1.1\r\n\r\n",25,r,1024)==-1);
    std::string longPath="GET /"+std::string(100,'a')+" HTTP/1.1\r\n\r\n";
    assert(parseRequest(longPath.c_str(),longPath.size(),r,1024)==-1);
    std::string endless(3000,'a');
    assert(parseRequest(endless.c_str(),endless.size(),r,1024)==-1);      // no head in 2 KB: refused
    puts("PASS: HTTP requests");
}
static void answers() {
    char a1[]="HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: 11\r\n\r\n{\"a\":\"b\"}  xx";
    Answer a;
    assert(parseAnswer(a1,strlen(a1),a) && a.status==200 && a.length==11 && !memcmp(a.body,"{\"a\":\"b\"}  ",11));
    char a2[]="HTTP/1.1 401 Unauthorized\r\nTransfer-Encoding: chunked\r\n\r\n5\r\n{\"err\r\nA;x=1\r\nor\":\"bad\"}\r\n0\r\n\r\n";
    assert(parseAnswer(a2,strlen(a2),a) && a.status==401 && a.length==15 && !memcmp(a.body,"{\"error\":\"bad\"}",15));
    char a3[]="HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\nFFFF\r\nabc";
    assert(!parseAnswer(a3,strlen(a3),a));                                  // chunk longer than what came
    char a4[]="HTTP/1.1 200 OK\r\nContent-Length: 50\r\n\r\nshort";
    assert(!parseAnswer(a4,strlen(a4),a));
    char a5[]="HTTP/1.1 204 No Content\r\n\r\n";
    assert(parseAnswer(a5,strlen(a5),a) && a.status==204 && a.length==0);
    char a6[]="SSH-2.0\r\n\r\n";
    assert(!parseAnswer(a6,strlen(a6),a));
    puts("PASS: HTTP answers");
}
static void json() {
    const char login[]=R"({"sessionToken":"tok\/en\u0041","user":{"uid":"u-1","email":"x@y.z","emailVerified":true,"rulesVersion":3,)"
                       R"("connectCode":null,"userJson":{"uid":"u-1","playKey":"k"},"tags":[1,{"a":[true,false]},"s"]}})";
    char v[64];
    assert(jsonString(login,strlen(login),"sessionToken",v,sizeof v) && !strcmp(v,"tok/enA"));
    assert(jsonString(login,strlen(login),"user.email",v,sizeof v) && !strcmp(v,"x@y.z"));
    assert(jsonString(login,strlen(login),"user.userJson.playKey",v,sizeof v) && !strcmp(v,"k"));
    assert(!jsonString(login,strlen(login),"user.connectCode",v,sizeof v));    // null is no string
    assert(!jsonString(login,strlen(login),"user.rulesVersion",v,sizeof v));
    assert(!jsonString(login,strlen(login),"missing",v,sizeof v));
    assert(!jsonString(login,strlen(login)-1,"sessionToken",v,sizeof v));      // cut: refused whole
    assert(!jsonString(login,strlen(login),"sessionToken",v,5) && !v[0]);       // too long for the buffer
    const char name[]=R"({"displayName":"Z\u00e9ro \ud83d\ude00 \"q\""})";
    assert(jsonString(name,strlen(name),"displayName",v,sizeof v) && !strcmp(v,"Z\xc3\xa9ro \xf0\x9f\x98\x80 \"q\""));
    const char lone[]=R"({"displayName":"\udc00"})";
    assert(!jsonString(lone,strlen(lone),"displayName",v,sizeof v));
    const char nul[]=R"({"displayName":"a\u0000b"})";
    assert(!jsonString(nul,strlen(nul),"displayName",v,sizeof v));
    const char raw[]="{\"displayName\":\"a\nb\"}";
    assert(!jsonString(raw,strlen(raw),"displayName",v,sizeof v));             // control characters must be escaped
    std::string deep(40,'[');
    deep="{\"a\":"+deep+std::string(40,']')+",\"b\":\"c\"}";
    assert(!jsonString(deep.c_str(),deep.size(),"b",v,sizeof v));             // bounded depth
    char esc[64];
    assert(jsonEscape("a\"b\\c\n\x01",esc,sizeof esc) && !strcmp(esc,"a\\\"b\\\\c\\u000a\\u0001"));
    assert(!jsonEscape("0123456789",esc,5) && !esc[0]);
    char html[64];
    assert(htmlEscape("<b>&\"'",html,sizeof html) && !strcmp(html,"&lt;b&gt;&amp;&quot;&#39;"));
    // the server's own messages (crates/accounts/src/error.rs)
    char msg[120];
    const char e401[]=R"({"error":{"code":"bad_credentials","message":"Wrong email or password"}})";
    errorText(401,e401,strlen(e401),msg,sizeof msg); assert(!strcmp(msg,"Wrong email or password"));
    const char e429[]=R"({"error":{"code":"rate_limited","message":"Too many attempts. Try again in 42 s."}})";
    errorText(429,e429,strlen(e429),msg,sizeof msg); assert(!strcmp(msg,"Too many attempts. Try again in 42 s."));
    const char e409[]=R"({"error":{"code":"not_activated","message":"Verify your email and pick a connect code first"}})";
    errorText(409,e409,strlen(e409),msg,sizeof msg); assert(!strcmp(msg,"Verify your email and pick a connect code first"));
    errorText(502,"<html>",6,msg,sizeof msg); assert(!strcmp(msg,"Brawl Online is busy. Try again later."));
    errorText(418,nullptr,0,msg,sizeof msg); assert(!strcmp(msg,"Brawl Online declined the sign-in (418)."));
    errorText(401,nullptr,0,msg,sizeof msg); assert(!strcmp(msg,"Wrong email or password"));
    puts("PASS: JSON and Brawl Online's messages");
}
static void profiles() {
    // GET /v1/me/user-json (crates/accounts/src/api.rs UserJson)
    const char user[]=R"({"uid":"0f8fad5b-d9cb-469f-a165-70867728950e","playKey":"abcDEF123_-xyzabcDEF123_-xyzabcDEF123_-xyz0",)"
                      R"("connectCode":"TEST#12","displayName":"Tester","latestVersion":"0.2.64"})";
    UserJson u;
    assert(!readUser(user,strlen(user),u));
    assert(!strcmp(u.connectCode,"TEST#12") && !strcmp(u.displayName,"Tester"));
    const char* game="Project+:0123456789abcdef0123456789abcdef";
    Byte p[ProfileSize];
    assert(encodeProfile(u,game,p));
    // The same bytes as the companion's encode (python: struct ">4s64s256s9s61s42s" + CRC-32), checked by its CRC
    assert(!memcmp(p,"BWA1",4) && !memcmp(p+4,u.uid,36) && !p[40] && !memcmp(p+324,"TEST#12",7) && !memcmp(p+394,game,41) && !p[435]);
    const unsigned crc=crc32(p,436);
    assert(p[436]==Byte(crc>>24) && p[439]==Byte(crc));
    FILE* f=fopen("signin-profile.bin","wb"); assert(f && fwrite(p,1,ProfileSize,f)==ProfileSize); fclose(f);
    assert(!encodeProfile(u,"Project+:0123",p) && !p[0]);
    assert(!encodeProfile(u,"Project+:0123456789ABCDEF0123456789abcdef",p));   // lower-case hex only
    const char* bad[]={
        R"({"uid":"u","playKey":"k","connectCode":"test#12","displayName":"T"})",
        R"({"uid":"u","playKey":"k","connectCode":"ABCDE#1","displayName":"T"})",
        R"({"uid":"u","playKey":"k","connectCode":"AB#0","displayName":"T"})",
        R"({"uid":"u","playKey":"k","connectCode":"AB#12345","displayName":"T"})",
        R"({"uid":"u","playKey":"k","connectCode":"AB#12","displayName":" "})",
        R"({"uid":"u u","playKey":"k","connectCode":"AB#12","displayName":"T"})",
        R"({"uid":"u","playKey":"k","connectCode":"AB#12"})",
        R"({"uid":"u","playKey":"k","connectCode":"AB#12","displayName":"0123456789012345678901234567890123456789012345678901234567890"})",
    };
    for(const char* b:bad) { assert(readUser(b,strlen(b),u)); for(unsigned i=0;i<sizeof u;++i) assert(!((Byte*)&u)[i]); }
    const char ok[]=R"({"uid":"u","playKey":"k","connectCode":"ABC#9999","displayName":"Z\u00e9"})";
    assert(!readUser(ok,strlen(ok),u));
    const char nine[]=R"({"uid":"u","playKey":"k","connectCode":"ABCD#9999","displayName":"Z"})";
    assert(readUser(nine,strlen(nine),u));   // 9 characters do not fit the 9-byte field (the companion refuses them too)
    puts("PASS: user-json and bo-player.bin");
}
static void gameKeys() {
    const char* d[4]={"-","aa","bb","-"};
    char text[512];
    unsigned n=buildKeyText("2e03",d,text,sizeof text);
    assert(n && !strcmp(text,"boot=2e03\nNETPLAY.GCT=-\nNETBOOST.GCT=aa\nRSBE01.GCT=bb\nBOOST.GCT=-\n"));
    unsigned char sha[32];
    sha256((const unsigned char*)text,n,sha);
    char key[42];
    gameKey(sha,key);
    // python: "Project+:"+hashlib.sha256(text.encode()).hexdigest()[:32]
    assert(!strcmp(key,"Project+:2fb5a126c1236d2612776c91ee09c2b5"));
    assert(gameKeyValid(key));
    assert(!buildKeyText("2e03",d,text,20));
    puts("PASS: game key");
}
static void qrcodes(const char* dir) {
    const char* texts[]={"http://192.168.1.23/?c=ABCDEF","http://10.0.0.5:8080/?c=XYZ234","HELLO",
                         "http://192.168.100.200:8080/?c=QRSTUV","0123456789012345678901234567890123456789012345678901234567890123456789012345678901234567890123456789012"};
    unsigned i=0;
    for(const char* t:texts) {
        static Qr q;
        assert(qrEncode(t,q));
        assert(q.size>=21 && q.size<=41 && (q.size-17)%4==0);
        // the finder patterns' corners are dark, their separators light
        assert(q.dark[0][0] && q.dark[0][q.size-1] && q.dark[q.size-1][0] && !q.dark[7][7] && q.dark[q.size-8][8]);
        if(dir) {
            char path[256];
            snprintf(path,sizeof path,"%s/qr%u.txt",dir,i++);
            FILE* f=fopen(path,"w");
            assert(f);
            fprintf(f,"%s\n",t);
            for(int y=0;y<q.size;++y) { for(int x=0;x<q.size;++x) fputc(q.dark[y][x]?'1':'0',f); fputc('\n',f); }
            fclose(f);
        }
    }
    static Qr q;
    assert(!qrEncode(std::string(200,'x').c_str(),q));
    puts("PASS: QR codes built");
}
int main(int argc,char** argv) {
    assert(validPhoneEmail("player+one@example.invalid"));
    for(auto s:{"","abc","@host","a@","x@@y","x@y.","x@.y","a b@host","x@y\n"}) assert(!validPhoneEmail(s));
    forms(); codes(); requests(); answers(); json(); profiles(); gameKeys(); qrcodes(argc>1?argv[1]:nullptr);
    puts("ALL SIGN-IN HOST TESTS PASS");
}
