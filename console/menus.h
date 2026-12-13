// Project+ Wii 3.2.1 Lite and Full share these assets. Read only.
static const struct MenuAsset { const char *path,*label; Byte digest[32]; unsigned size; } menuAssets[]={
        {"sd:/Project+/pf/info2/info.pac","HUD",{228,31,23,99,199,56,159,238,129,160,134,36,199,125,188,103,31,88,117,174,20,122,45,174,37,244,210,70,91,32,7,27},353458},
        {"sd:/Project+/pf/info2/info_training.pac","Training",{255,82,208,252,171,23,106,22,155,156,105,155,24,54,237,12,122,41,217,104,25,77,12,141,160,240,154,73,26,177,115,189},415175},
        {"sd:/Project+/pf/module/sora_menu_main.rel","Menu module",{62,211,20,99,13,244,13,56,194,31,215,138,74,57,71,11,243,202,76,51,46,71,52,108,221,103,72,214,41,233,9,45},356324},
        {"sd:/Project+/pf/menu2/mu_menumain.pac","Main menu",{154,54,145,69,106,239,74,75,96,194,12,226,141,226,113,149,111,59,196,147,204,255,147,253,213,216,247,170,153,206,73,130},5048053},
    };
static const char* checkMenus() {
    for(const auto& f:menuAssets) if(!matches(f.path,f.digest)) return f.label;
    return nullptr;
}
