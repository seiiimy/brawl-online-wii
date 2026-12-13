#pragma once
// Two small, local Project+ settings files. Never stage into an existing name.
// If rollback itself fails, retain the backup and block another replacement.
#include <cerrno>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <string>
#include <sys/stat.h>
#include <unistd.h>
#ifdef _WIN32
#include <io.h>
#endif

namespace settingsStore {
using std::string;
inline bool missing(const string& name) {
    struct stat st;
    errno=0;
    return stat(name.c_str(),&st)!=0 && errno==ENOENT;
}

inline bool read(const string& name,string& data) {
    struct stat st;
    if(stat(name.c_str(),&st) || !S_ISREG(st.st_mode) ||
       st.st_size<0 || static_cast<unsigned long long>(st.st_size)>65536) return false;
    FILE* file=fopen(name.c_str(),"rb");
    if(!file) return false;
    data.resize(static_cast<size_t>(st.st_size));
    bool ok=(data.empty() || fread(&data[0],1,data.size(),file)==data.size()) &&
        fgetc(file)==EOF && !ferror(file) && data.find('\0')==string::npos;
    return fclose(file)==0 && ok;
}

struct Edit {
    string live,stage,backup,before,after;
    bool present=false,owned=false,moved=false,installed=false;
    explicit Edit(const string& path):live(path),stage(path+".bo-new"),backup(path+".bo-old") {}
    bool load() {
        if(!missing(stage) || !missing(backup)) return false;
        present=!missing(live);
        return !present || read(live,before);
    }
    bool matches(const string& name,const string& expected) const {
        string bytes;
        return read(name,bytes) && bytes==expected;
    }
    bool unchanged() const { return present?matches(live,before):missing(live); }
    bool prepare() {
        if(after.empty() || after.size()>65536 || !unchanged() || !missing(backup)) return false;
        int flags=O_CREAT|O_EXCL|O_WRONLY;
#ifdef O_BINARY
        flags|=O_BINARY;
#endif
        int fd=open(stage.c_str(),flags,0600);
        if(fd<0) return false;
        owned=true;
        bool ok=write(fd,after.data(),after.size())==static_cast<int>(after.size());
#ifdef _WIN32
        ok=ok && _commit(fd)==0;
#else
        ok=ok && fsync(fd)==0;
#endif
        return close(fd)==0 && ok && matches(stage,after);
    }
    bool replace() {
        if(!owned || !matches(stage,after) || !unchanged() || !missing(backup)) return false;
        if(present) {
            if(rename(live.c_str(),backup.c_str())) return false;
            moved=true;
            if(!matches(backup,before)) return false;
        }
        if(!missing(live) || rename(stage.c_str(),live.c_str())) return false;
        owned=false;
        installed=true;
        return matches(live,after);
    }
    void undo() {
        if(installed && matches(live,after) && missing(stage) && !rename(live.c_str(),stage.c_str()))
            owned=true;
        if(moved && missing(live) && matches(backup,before))
            rename(backup.c_str(),live.c_str());
        if(owned && (!moved || unchanged()) && matches(stage,after))
            remove(stage.c_str());
    }
    void finish() {
        if(moved && matches(live,after) && matches(backup,before)) remove(backup.c_str());
    }
};

inline bool commit(Edit* first,Edit* second) {
    if((first && !first->prepare()) || (second && !second->prepare()) ||
       (first && !first->replace()) || (second && !second->replace())) {
        if(second) second->undo();
        if(first) first->undo();
        return false;
    }
    if(first) first->finish();
    if(second) second->finish();
    return true;
}

// Preserve comments, unfamiliar keys and line endings. A loader alias read by
// Project+ must not override the selected video mode on the next boot.
inline bool loader(Edit& edit,const char* const* keys,const int* values,const char* nandPath,unsigned changed) {
    if(!edit.load()) return false;
    bool seen[11]={};
    const string& text=edit.before;
    auto append=[&](int index) {
        char line[128];
        if(index==9) snprintf(line,sizeof line,"%s = %s",keys[index],nandPath);
        else snprintf(line,sizeof line,"%s = %d",keys[index],values[index]);
        edit.after+=line;
        seen[index]=true;
    };
    for(size_t begin=0;begin<text.size();) {
        size_t end=text.find('\n',begin);
        if(end==string::npos) end=text.size();
        string line=text.substr(begin,end-begin);
        size_t eq=line.find('=');
        int index=-1;
        if(eq!=string::npos) {
            string key=line.substr(0,eq);
            size_t first=key.find_first_not_of(" \t"),last=key.find_last_not_of(" \t");
            if(first!=string::npos) {
                key=key.substr(first,last-first+1);
                if(key=="video_mode") index=0;
                for(int k=0;k<11;++k) if(key==keys[k]) index=k;
            }
        }
        if(index<0 || !(changed&(1u<<index))) edit.after+=line;
        else {
            append(index);
            if(!line.empty() && line[line.size()-1]=='\r') edit.after+='\r';
        }
        if(end<text.size()) edit.after+='\n';
        begin=end+1;
    }
    for(int i=0;i<11;++i) if(!seen[i] && (changed&(1u<<i))) {
        if(!edit.after.empty() && edit.after[edit.after.size()-1]!='\n') edit.after+='\n';
        append(i);
        edit.after+='\n';
    }
    return true;
}

inline tinyxml2::XMLElement* section(tinyxml2::XMLDocument& doc,tinyxml2::XMLElement* parent,const char* name) {
    if(!parent) return nullptr;
    auto* child=parent->FirstChildElement(name);
    if(child) return child->NextSiblingElement(name)?nullptr:child;
    child=doc.NewElement(name);
    return parent->InsertEndChild(child)?child:nullptr;
}

inline bool xml(Edit& edit,const char* platform,int method,bool boot,bool debug,unsigned changed) {
    using namespace tinyxml2;
    if(!edit.load() || method<0 || method>2) return false;
    XMLDocument doc;
    if(edit.present) {
        if(edit.before.empty() || doc.Parse(edit.before.c_str(),edit.before.size())!=XML_SUCCESS) return false;
    } else doc.InsertEndChild(doc.NewElement("root"));
    auto* root=doc.RootElement();
    if(!root || strcmp(root->Name(),"root") || root->NextSiblingElement()) return false;
    auto* launcher=section(doc,root,"launcher");
    auto* config=section(doc,launcher,"config");
    auto* local=section(doc,config,platform);
    if(!local) return false;
    const char* keys[]={"loadMethod","autoBoot","debugToFile"};
    const char* values[]={method==1?"disc":method==2?"usb":"auto",boot?"true":"false",debug?"true":"false"};
    for(int i=0;i<3;++i) {
        if(!(changed&(1u<<i))) continue;
        auto* elem=section(doc,local,keys[i]);
        if(!elem || elem->FirstChildElement()) return false;
        elem->DeleteChildren();
        elem->InsertEndChild(doc.NewText(values[i]));
    }
    XMLPrinter printer;
    doc.Print(&printer);
    edit.after=printer.CStr();
    XMLDocument check;
    return check.Parse(edit.after.c_str(),edit.after.size())==XML_SUCCESS;
}
}
