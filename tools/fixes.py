# Each fix: id, a one-line description, and edits (path relative to G1R\Script, old snippet, new snippet,
# optional count: how often the snippet occurs, default 1; every occurrence is replaced).
# Snippets use \n (the game files are compared with CRLF turned into LF).
CONV = "Story\\G1R\\Conversation\\"
MIGRATION = "SavegameMigration\\SavegameMigrationScript_G1R.as"
MEETKIRGO = "Quest::OldCamp_OCCHAPTER3_RANKUPGUARD_RANKUPGUARD_OBJ_MEETKIRGO"
LURE = "Quest::OldMine_OMCHAPTER2_SNIPESDEAL_SNIPESDEAL_OBJ_LURE"
# Lares' almanac-talk line or his "castle's off limit ... but" line
HEARD_LARES = ("(Hero.HasListenedTo(LocText(\"TEXT_WIP_AGXCIAC_20240904_191104\"))"
               " || Hero.HasListenedTo(LocText(\"TEXT_WIP_RRBFMML_20240415_122504\")))")

FIXES = [
    {
        "id": "diego-fisk-vote",
        "desc": "Diego counts Fisk's completed fence job independently of Thorus's Mordrag quest",
        # Both the line and the five points are inside the last Mordrag branch. Close that
        # branch after the penalty. Keep the original conditions for the replacement reminder.
        "edits": [
            (CONV + "Conversation_OC_STT_DIEGO.as",
             "                    DB(int64(0x7fbf89a2314419f5), Quest::OldCamp_OCCHAPTER1_FISKNEWDEALER",
             "                }\n"
             "                DB(int64(0x7fbf89a2314419f5), Quest::OldCamp_OCCHAPTER1_FISKNEWDEALER"),
            (CONV + "Conversation_OC_STT_DIEGO.as",
             "                    else if ((G1R.MordragKO_StayAtNC != 0) || (G1R.MordragKO_Exiled != 0))",
             "                else if ((G1R.MordragKO_StayAtNC != 0 || G1R.MordragKO_Exiled != 0)\n"
             "                    && (Quest::OldCamp_OCCHAPTER1_MORDRAGKO == nullptr\n"
             "                        || (!Quest::OldCamp_OCCHAPTER1_MORDRAGKO.IsRunning() && !Quest::OldCamp_OCCHAPTER1_MORDRAGKO.HasSucceeded())))"),
            (CONV + "Conversation_OC_STT_DIEGO.as",
             "                }\n                DB(int64(0x7fbf89a2314419fb), G1R.Points_OC > 15);",
             "                DB(int64(0x7fbf89a2314419fb), G1R.Points_OC > 15);"),
        ],
    },
    {
        "id": "cord-price",
        "desc": "Cord's one-handed training costs the 30 ore his dialogue names, not the skill's 50",
        "edits": [
            (CONV + "Conversation_NC_SLD_CORD_709.as",
             "Hero != nullptr && Hero.HasEnoughOreToLearnSkill(UGE_Skill_Melee_OneHanded_Trained)",
             "Hero != nullptr && Hero.Inventory.GetOreCount() >= 30", 2),
            (CONV + "Conversation_NC_SLD_CORD_709.as",
             "                        Hero.LearnSkill(UGE_Skill_Melee_OneHanded_Trained);\n",
             "                        Hero.UP_LearnSkillForOre(UGE_Skill_Melee_OneHanded_Trained, 30);\n"),
        ],
    },
    {
        "id": "swampweed-fail",
        "desc": "The Sleeper summoning fails the swampweed quests only while they are still running",
        "edits": [(
            "Story\\Support\\G1R\\StoryFunctions.as",
            "    G1R::Quest::SwampCamp_SCCHAPTER1_DRUGMONOPOL.FailQuest();\n"
            "    G1R::Quest::SwampCamp_SCCHAPTER2_KRAUTBOTE.FailQuest();\n",
            "    if (G1R::Quest::SwampCamp_SCCHAPTER1_DRUGMONOPOL != nullptr && G1R::Quest::SwampCamp_SCCHAPTER1_DRUGMONOPOL.IsRunning())\n"
            "        G1R::Quest::SwampCamp_SCCHAPTER1_DRUGMONOPOL.FailQuest();\n"
            "    if (G1R::Quest::SwampCamp_SCCHAPTER2_KRAUTBOTE != nullptr && G1R::Quest::SwampCamp_SCCHAPTER2_KRAUTBOTE.IsRunning())\n"
            "        G1R::Quest::SwampCamp_SCCHAPTER2_KRAUTBOTE.FailQuest();\n",
        )],
    },
    {
        "id": "diggers-release",
        "desc": "Becoming a Fire Mage fails the guard rank-up and also sends the recruited diggers back to work",
        "edits": [(
            CONV + "Conversation_OC_KDF_CORRISTO_402.as",
            "                    Quest::OldCamp_OCCHAPTER3_RANKUPGUARD.FailQuest();\n",
            "                    G1R.ReturnToDefaultDailyroutine();\n"
            "                    Quest::OldCamp_OCCHAPTER3_RANKUPGUARD.FailQuest();\n",
        )],
    },
    {
        "id": "kirgo-loop",
        "desc": "Kirgo's ambush starts once; after it, his win talk opens when the bandits are dead",
        "edits": [
            # the ambush topic: never again once it has run (it succeeds MEETKIRGO)
            (CONV + "Conversation_OC_GRD_KIRGO_251.as",
             "                if (G1R.RecruitedDiggers != 3)\n                    return false;\n",
             "                if (G1R.RecruitedDiggers != 3)\n                    return false;\n"
             f"                \n                if ({MEETKIRGO} != nullptr && {MEETKIRGO}.HasSucceeded())\n"
             "                    return false;\n"),
            # the win topic: needed the hero to have heard "There they are!", which a cut-off ambush talk skips
            (CONV + "Conversation_OC_GRD_KIRGO_251.as",
             "            default Rules.RequireCharacterHasListenedTo(n\"HERO\", LocText(\"TEXT_WIP_OHRCFQN_20241217_120452\"), int64(0x44869f122f483ad5));\n",
             ""),
            (CONV + "Conversation_OC_GRD_KIRGO_251.as",
             "                if (NC_ORG_ROGUE33_882N != nullptr && !NC_ORG_ROGUE33_882N.IsEveryoneOfThisKindDead())\n",
             f"                if ({MEETKIRGO} == nullptr || !{MEETKIRGO}.HasSucceeded())\n"
             "                    return false;\n                \n"
             "                if (NC_ORG_ROGUE33_882N != nullptr && !NC_ORG_ROGUE33_882N.IsEveryoneOfThisKindDead())\n"),
        ],
    },
    {
        "id": "snipes-deal",
        "desc": "Snipes pays once Aaron was lured away, even if Aaron is back on his post",
        "edits": [
            (CONV + "Conversation_OM_VLK_SNIPES_584.as",
             "                if (Aaron != nullptr && !Aaron.HasAssignedDailyRoutine(UDailyRoutine_OM_GRD_Aaron_262_Trick))\n",
             "                if (Aaron != nullptr && !Aaron.HasAssignedDailyRoutine(UDailyRoutine_OM_GRD_Aaron_262_Trick)\n"
             f"                    && ({LURE} == nullptr || !{LURE}.HasSucceeded()))\n"),
            # the key offer only when Snipes still has the key, else BUYKEY could never be finished
            (CONV + "Conversation_OM_VLK_SNIPES_584.as",
             "                Quest::OldMine_OMCHAPTER2_SNIPESDEAL_SNIPESDEAL_OBJ_BUYKEY.StartQuest();\n",
             "                if (Snipes != nullptr && Snipes.HasItem(UItKe_Om_02, 1, 1))\n"
             "                    Quest::OldMine_OMCHAPTER2_SNIPESDEAL_SNIPESDEAL_OBJ_BUYKEY.StartQuest();\n"),
        ],
    },
    {
        "id": "saturas-focus",
        "desc": "Y'Berion's focus is handed to Saturas like the other foci (GiveItemToLook could freeze the talk)",
        "edits": [(
            CONV + "Conversation_NC_KDW_SATURAS_600.as",
            "                Hero.AI.GiveItemToLook(Saturas, UItMs_Focus_01, 1);\n"
            "                DC(int64(0x55f4b65ae2ef8662), EConversationDebugInfo::Done);\n"
            "                DC(int64(0x55f4b65ae2ef868c), EConversationDebugInfo::Executing);\n"
            "                Hero.RemoveItemFromInventory(UItMs_Focus_01, 1, 0);\n",
            "                Hero.AI.GiveItemTo(Saturas, UItMs_Focus_01, 1);\n"
            "                DC(int64(0x55f4b65ae2ef8662), EConversationDebugInfo::Done);\n"
            "                DC(int64(0x55f4b65ae2ef868c), EConversationDebugInfo::Executing);\n"
            "                Saturas.RemoveItemFromInventory(UItMs_Focus_01, 1, 0);\n",
        )],
    },
    {
        "id": "stone-routine",
        # Added as a branch of its own above the game's if, whose two "Print(Skipped ...)" lines stay: New Balance
        # replaces those lines, and its patch fails when a line near them differs (shared/compat/check.py).
        "desc": "Stone goes to the camp he agreed to after the escort instead of following forever",
        "edits": [
            (CONV + "Conversation_OCR_GRD_STONE_219.as",
             "                DB(int64(0x8a1f86bb7cf2c4c2), G1R.ForgedRivalries3_StoneKnowsDarrionAccept != 0);\n",
             "                DB(int64(0x8a1f86bb7cf2c4c2), G1R.ForgedRivalries3_StoneKnowsDarrionAccept != 0);\n"
             "                if (G1R.ForgedRivalries3_StoneKnowsDarrionAccept != 0)\n"
             "                    Stone.ExchangeDailyRoutineToClass(UDailyRoutine_OCR_GRD_Stone_219_ScNew);\n"
             "                else\n"
             "                    Stone.ExchangeDailyRoutineToClass(UDailyRoutine_OCR_GRD_Stone_219_NcNew);\n"),
        ],
    },
    {
        "id": "cronos-messenger",
        "desc": "Cronos' messenger job opens after Lares' castle hint or Cronos' own letter talk, not only after the almanac talk",
        "edits": [
            # the topic needed Lares' almanac-talk line; his castle line and Cronos' letter talk lead here too
            (CONV + "Conversation_NC_KDW_CRONOS_604.as",
             "            default Rules.RequireCharacterHasListenedTo(n\"HERO\", LocText(\"TEXT_WIP_AGXCIAC_20240904_191104\"), int64(0xffe334defa1e88a9));\n",
             ""),
            (CONV + "Conversation_NC_KDW_CRONOS_604.as",
             "                if (Hero != nullptr && !Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_NewCamp))\n                    return false;\n",
             "                if (Hero != nullptr && !Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_NewCamp))\n                    return false;\n"
             "                \n"
             f"                if (Hero != nullptr && !{HEARD_LARES} && !Hero.HasListenedTo(LocText(\"DIA_CRONOS_BRIEF_08_03\")))\n"
             "                    return false;\n"),
            # "He said you could help me get into the castle?" fits both Lares lines
            (CONV + "Conversation_NC_KDW_CRONOS_604.as",
             "                if (Hero != nullptr && Hero.HasListenedTo(LocText(\"TEXT_WIP_AGXCIAC_20240904_191104\")))\n",
             f"                if (Hero != nullptr && {HEARD_LARES})\n"),
        ],
    },
    {
        "id": "lee-bridge",
        "desc": "Lee waits on the bridge until his chapter 4 talk about his past has happened",
        "edits": [
            # the Lee/Saturas briefing before the Fire Mages mission could still play on the return and send
            # Lee home right after Saturas sent him to the bridge
            (CONV + "Conversation_NC_KDW_SATURAS_600.as",
             "                if (Saturas != nullptr && !Saturas.IsCloseToCharacter(Lee, 500.0f))\n                    return false;\n",
             "                if (Saturas != nullptr && !Saturas.IsCloseToCharacter(Lee, 500.0f))\n                    return false;\n"
             "                \n                if (G1R.FireMagesDead != 0)\n                    return false;\n"),
            # finding Xardas sent Lee home even when the hero had not been to the bridge yet
            (CONV + "Conversation_XT_DMB_XARDAS_404.as",
             "                if (ensure(IsValid(Lee))) { Lee.ExchangeDailyRoutineToClass(UDailyRoutine_NC_SLD_Lee_700_Start); }\n",
             "                if (ensure(IsValid(Lee)) && (Hero == nullptr || Hero.HasListenedTo(LocText(\"SLD_700_LEE_DAMNPAST_INFO_08_02\")))) { Lee.ExchangeDailyRoutineToClass(UDailyRoutine_NC_SLD_Lee_700_Start); }\n"),
        ],
    },
    {
        "id": "unset-story-values",
        "desc": "The game's save migrations read a story value that was never set as -1, not 0: treat it as 0",
        # tested 2026-11-05: GetStoryValueInt32 gives -1 for FireMagesDead before the Fire Mages die (a value
        # set to 1 reads 1), so "== 0" failed Thorus's running bandit camp quest on every load, moved the gate
        # guard and Sharky to their after-Fire-Mages routines, and sent Stone to the Swamp Camp
        "edits": [
            (MIGRATION, "GetStoryValueInt32(G1R::UStoryG1R, n\"FireMagesDead\") == 0",
             "GetStoryValueInt32(G1R::UStoryG1R, n\"FireMagesDead\") <= 0", 4),
            (MIGRATION, "GetStoryValueInt32(G1R::UStoryG1R, n\"ExploreSunkenTower\") == 0",
             "GetStoryValueInt32(G1R::UStoryG1R, n\"ExploreSunkenTower\") <= 0", 2),
            (MIGRATION, "GetStoryValueInt32(G1R::UStoryG1R, n\"ForgedRivalries3_StoneKnowsDarrionAccept\") != 0",
             "GetStoryValueInt32(G1R::UStoryG1R, n\"ForgedRivalries3_StoneKnowsDarrionAccept\") > 0"),
        ],
    },
    {
        "id": "syra-saved",
        "desc": "Saturas' Fire Mage talk spares Syra once she thanked you for the eight dead (WomenSaved)",
        # her thank-you talk sets WomenSaved; Saturas only checked the escape plan quest and the eight dead
        # with that quest never started, so a started-but-unfinished escape plan still killed her.
        # UP_SyraSparedByChoice is the hook for Optional Tweaks (false when the tweaks mod is not loaded).
        "edits": [(
            CONV + "Conversation_NC_KDW_SATURAS_600.as",
            "if ((Quest::OldCamp_OCCHAPTER4_ESCAPEPLAN != nullptr && Quest::OldCamp_OCCHAPTER4_ESCAPEPLAN.HasSucceeded()) ||",
            "if (G1R.WomenSaved != 0 || UP_SyraSparedByChoice(Hero) || (Quest::OldCamp_OCCHAPTER4_ESCAPEPLAN != nullptr && Quest::OldCamp_OCCHAPTER4_ESCAPEPLAN.HasSucceeded()) ||",
        )],
    },
    # --- 1.0.9: from the Russian Steam bug tracker (Shifroval) ---
    {
        "id": "milten-ritual-book",
        "desc": "Milten's Fire Mage talk opens after Corristo's first refusal, not only after one optional follow-up line",
        # Corristo's "Milten was an exception" sits in an optional subtopic of his first refusal; every later
        # talk only says "the answer remains no", so a skipped subtopic blocked the Shadow's Fire Mage path
        "edits": [(
            CONV + "Conversation_OC_KDF_MILTEN.as",
            "LocText(\"TEXT_WIP_BPPCYMI_20250120_152417\"), int64(0x58f395bf0c1adf6a)",
            "LocText(\"TEXT_WIP_BPPCYMI_20250120_152259\"), int64(0x58f395bf0c1adf6a)",
        )],
    },
    {
        "id": "huno-sketch",
        "desc": "Huno hands Stone's key sketch back after looking at it, so Darrion can still forge the key",
        "edits": [(
            CONV + "Conversation_OC_VLK_HUNO_538.as",
            "                Huno.AI.Say(LocText(\"TEXT_WIP_QVABRVD_20241212_103047\"));\n",
            "                Huno.AI.Say(LocText(\"TEXT_WIP_QVABRVD_20241212_103047\"));\n"
            "                if (Hero != nullptr && !Hero.HasItem(UItMs_StoneSketch, 1, 0))\n"
            "                {\n"
            "                    if (!Huno.HasItem(UItMs_StoneSketch, 1, 0))\n"
            "                        Huno.AddItemToInventory(UItMs_StoneSketch, 1);\n"
            "                    Huno.AI.GiveItemTo(Hero, UItMs_StoneSketch, 1);\n"
            "                }\n",
        )],
    },
    {
        "id": "darrion-sketch",
        "desc": "Darrion only hands the key sketch back if the hero gave it to him (no second copy)",
        "edits": [
            (CONV + "Conversation_SC_NOV_DARRION_1312.as",
             "                Darrion.AddItemToInventory(UItMs_StoneSketch, 1);\n",
             "                if (Hero != nullptr && !Hero.HasItem(UItMs_StoneSketch, 1, 0))\n"
             "                    Darrion.AddItemToInventory(UItMs_StoneSketch, 1);\n", 2),
            (CONV + "Conversation_SC_NOV_DARRION_1312.as",
             "                Darrion.AI.GiveItemTo(Hero, UItMs_StoneSketch, 1);\n",
             "                if (Hero != nullptr && !Hero.HasItem(UItMs_StoneSketch, 1, 0))\n"
             "                    Darrion.AI.GiveItemTo(Hero, UItMs_StoneSketch, 1);\n", 2),
        ],
    },
    {
        "id": "gornadun-duel",
        "desc": "Beating Gor Na Dun before the chapter 2 duel no longer cancels the duel",
        # his "Not bad" talk played after any win over him and hid the duel for good; it now waits for the
        # duel, and the duel no longer checks it (after a won duel Templar_Duel stays 1, which hides it)
        "edits": [
            (CONV + "Conversation_SC_TPL_GORNADUN_1411.as",
             "            default Rules.HideIfKnows(UGorNaDun_89021);\n            \n"
             "            default Rules.RequireCharacterHasListenedTo(n\"HERO\", LocText(\"TEXT_WIP_EJJNSVE_20240403_155038\")",
             "            default Rules.RequireCharacterHasListenedTo(n\"HERO\", LocText(\"TEXT_WIP_EJJNSVE_20240403_155038\")"),
            (CONV + "Conversation_SC_TPL_GORNADUN_1411.as",
             "return Hero != nullptr && Hero.HasRecentlyDefeated(GorNaDun);",
             "return G1R.Templar_Duel == 1 && Hero != nullptr && Hero.HasRecentlyDefeated(GorNaDun);"),
        ],
    },
    {
        "id": "raven-delivery",
        "desc": "Raven lets the swampweed courier in instead of calling the guards on a hero with castle access",
        # castle access (Thorus' exterior permission) lets the hero past the house guard, but Raven's
        # "GUARDS!" checks only the interior permission
        "edits": [(
            CONV + "Conversation_OC_EBR_RAVEN_105.as",
            "                return G1R.Thorus_Permission_Interior == 0;\n",
            "                if (Quest::SwampCamp_SCCHAPTER2_KRAUTBOTE != nullptr && Quest::SwampCamp_SCCHAPTER2_KRAUTBOTE.IsRunning())\n"
            "                    return false;\n"
            "                \n"
            "                return G1R.Thorus_Permission_Interior == 0;\n",
        )],
    },
    {
        "id": "lee-quentin",
        "desc": "Lee no longer offers the Quentin job once Quentin was dealt with for the Old Camp or the Swamp Camp",
        # he only checked the Old Camp quest as a whole; done but unreported, the Fire Mage murder fails it
        "edits": [(
            CONV + "Conversation_NC_SLD_LEE_700.as",
            "                if (Hero != nullptr && Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_NewCamp_Mercenary) && Lee != nullptr && Lee.IsCloseToWaypoint(n\"FP_NC_SMALLTALK_23\"",
            "                if (Quest::OldCamp_OCCHAPTER3_OCBANDITSCAMP_OCBANDITSCAMP_OBJ_QUENTIN != nullptr && Quest::OldCamp_OCCHAPTER3_OCBANDITSCAMP_OCBANDITSCAMP_OBJ_QUENTIN.HasSucceeded())\n"
            "                    return false;\n"
            "                \n"
            "                if (Quest::SwampCamp_SCCHAPTER3_SCBANDITSCAMP_SCBANDITSCAMP_OBJ_QUENTIN != nullptr && Quest::SwampCamp_SCCHAPTER3_SCBANDITSCAMP_SCBANDITSCAMP_OBJ_QUENTIN.HasSucceeded())\n"
            "                    return false;\n"
            "                \n"
            "                if (Hero != nullptr && Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_NewCamp_Mercenary) && Lee != nullptr && Lee.IsCloseToWaypoint(n\"FP_NC_SMALLTALK_23\"",
        )],
    },
    {
        "id": "umakhal-after-uriziel",
        "desc": "Umakhal no longer escorts the hero again and restarts his quest after the Sleeper Temple access is done",
        "edits": [(
            CONV + "Conversation_OW_OPS_UMAKHAL_2402.as",
            "                if (G1R.HeroInsideThroneRoom != 0)\n                    return false;\n",
            "                if (G1R.HeroInsideThroneRoom != 0)\n                    return false;\n"
            "                \n"
            "                if (Quest::ORCENCLAVE_ACCESSSLEEPERTEMPLE != nullptr && Quest::ORCENCLAVE_ACCESSSLEEPERTEMPLE.HasSucceeded())\n"
            "                    return false;\n",
        )],
    },
    {
        "id": "stone-leave",
        "desc": "Stone's \"I'll be going\" stays available, so the hero is not forced to say the sketch was Darrion's idea",
        "edits": [(
            CONV + "Conversation_OCR_GRD_STONE_219.as",
            "            default Rules.HideIfKnows(UTopic_Stone_116267);\n",
            "",
        )],
    },
    {
        "id": "milten-gorn",
        "desc": "Milten's \"I spoke to Gorn\" topic hides once he has already agreed to the Uriziel plan",
        "edits": [(
            CONV + "Conversation_OC_KDF_MILTEN.as",
            "            default Rules.RequireCharacterHasListenedTo(n\"HERO\", LocText(\"TEXT_WIP_VACYRLF_20240725_173636\"), int64(0xd14ef02467f8de44));\n",
            "            default Rules.RequireCharacterHasListenedTo(n\"HERO\", LocText(\"TEXT_WIP_VACYRLF_20240725_173636\"), int64(0xd14ef02467f8de44));\n"
            "            \n"
            "            UFUNCTION(BlueprintOverride)\n"
            "            bool IsVisible() const\n"
            "            {\n"
            "                return Quest::SleeperTemple_STCHAPTER5_URIZIEL_URIZIEL_OBJ_MILTEN == nullptr || !Quest::SleeperTemple_STCHAPTER5_URIZIEL_URIZIEL_OBJ_MILTEN.HasSucceeded();\n"
            "            }\n",
        )],
    },
]

# --- 1.0.9 smaller fixes (journal, card entries, lines, exploits) ---
CONV = "Story\\G1R\\Conversation\\"

FIXES += [
    {
        "id": "ulbert-storageshed",
        "desc": "Ulbert's storage shed quest fails when the mine collapse removes him, instead of staying open",
        # YberionInvocation removes Ulbert from the world; the only fail was in Templar23's talk
        "edits": [(
            "Story\\Support\\G1R\\StoryFunctions.as",
            "    if(IsValid(FCharacterUniqueName(n\"OM_GRD_Ulbert_271\").NPCState))\n"
            "        FCharacterUniqueName(n\"OM_GRD_Ulbert_271\").NPCState.RemoveFromWorld();\n",
            "    if(IsValid(FCharacterUniqueName(n\"OM_GRD_Ulbert_271\").NPCState))\n"
            "        FCharacterUniqueName(n\"OM_GRD_Ulbert_271\").NPCState.RemoveFromWorld();\n"
            "    if(G1R::Quest::OldMine_OMCHAPTER2_STORAGESHED != nullptr && G1R::Quest::OldMine_OMCHAPTER2_STORAGESHED.IsRunning())\n"
            "        G1R::Quest::OldMine_OMCHAPTER2_STORAGESHED.FailQuest();\n",
        )],
    },
    {
        "id": "cipher-balor-tip",
        "desc": "Cipher only buys swampweed after Balor named him as the New Camp dealer",
        # his "What do you have on offer?" topic is also open for Baal Isidro's dealer job, which let the
        # herb sale (Balor's lead) through without the tip
        "edits": [(
            CONV + "Conversation_NC_ORG_CIPHER_873.as",
            "                return Hero != nullptr && Hero.HasItem(UItMi_Plants_Swampherb_01, 50, 0);\n",
            "                return G1R.Balor_TellsNCDealer != 0 && Hero != nullptr && Hero.HasItem(UItMi_Plants_Swampherb_01, 50, 0);\n",
        )],
    },
]
CONV = "Story\\G1R\\Conversation\\"
# Harlok was beaten and sent to the herb smasher (Ghorim's relief); he works IO_SC_SMASHER_01 from then on
HARLOK_WORKS = "Quest::SwampCamp_SCCHAPTER1_GHORIMSRELIEF_GHORIMSRELIEF_OBJ_HARLOK"


def _brannok_block(segments, indent="                "):
    # one UnlockDocumentSegment line per (camp document, segment) pair
    return "".join(
        indent + "GetCharacter(n\"Hero\").UnlockDocumentSegment(Document::UDocument_CH3_%sBANDITSCAMP, "
        "Document::UDocumentSegment_CH3_%sBANDITSCAMP_%s);\n" % (camp, camp, seg)
        for camp, seg in segments)


def _brannok_guarded(segments):
    # same lines, each camp's group only when that camp's bandit-camp quest was started
    quests = {"OC": "Quest::OldCamp_OCCHAPTER3_OCBANDITSCAMP",
              "NC": "Quest::NewCamp_NCCHAPTER3_NCBANDITSCAMP",
              "SC": "Quest::SwampCamp_SCCHAPTER3_SCBANDITSCAMP"}
    out = ""
    for camp in ("OC", "NC", "SC"):
        segs = [(c, s) for c, s in segments if c == camp]
        q = quests[camp]
        out += "                if (%s != nullptr && %s.HasBeenStarted())\n                {\n" % (q, q)
        out += _brannok_block(segs, "                    ")
        out += "                }\n"
    return out


_FOUND = [("OC", "FoundCamp"), ("OC", "Trust"), ("NC", "FoundCamp"), ("NC", "Trust"), ("SC", "FoundCamp"), ("SC", "Trust")]
_PROVED = [("OC", "TrustProved"), ("NC", "TrustProved"), ("SC", "TrustProved")]
_MAGES = [("OC", "Mages"), ("NC", "Mages"), ("SC", "Mages")]

FIXES += [
    {
        "id": "balor-third-batch",
        "desc": "Balor no longer sells a third swampweed batch once the hero has paid for Cipher's name",
        # the paid branch came before the Harvest == 1 check, so it repeated until Harvest reached 2
        "edits": [(
            CONV + "Conversation_SC_NOV_BALOR_1304.as",
            "                if (G1R.Balor_TellsNCDealer != 0)\n                {\n",
            "                if (G1R.Balor_TellsNCDealer != 0 && G1R.Balor_Harvest != 1)\n                {\n",
        )],
    },
    {
        "id": "ghorim-relieved",
        "desc": "Ghorim keeps sleeping after Harlok took over his smasher: no \"I slept through the ceremony\" line, "
                "and in chapter 3 he no longer joins Harlok at the same smasher",
        "edits": [
            (CONV + "Conversation_SC_NOV_GHORIM_1310.as",
             "                if (Quest::SwampCamp_SCCHAPTER3_ORCGRAVEYARD != nullptr && !Quest::SwampCamp_SCCHAPTER3_ORCGRAVEYARD.HasBeenStarted())\n"
             "                    return false;\n",
             "                if (Quest::SwampCamp_SCCHAPTER3_ORCGRAVEYARD != nullptr && !Quest::SwampCamp_SCCHAPTER3_ORCGRAVEYARD.HasBeenStarted())\n"
             "                    return false;\n"
             "                \n"
             "                if (" + HARLOK_WORKS + " != nullptr && " + HARLOK_WORKS + ".HasSucceeded())\n"
             "                    return false;\n"),
            (CONV + "Conversation_SC_GUR_CORANGAR_1202.as",
             "                if (ensure(IsValid(Ghorim))) { Ghorim.ExchangeDailyRoutineToClass(UDailyRoutine_SC_NOV_Ghorim_1310_Sleepy); }\n",
             "                if (" + HARLOK_WORKS + " == nullptr || !" + HARLOK_WORKS + ".HasSucceeded())\n"
             "                {\n"
             "                    if (ensure(IsValid(Ghorim))) { Ghorim.ExchangeDailyRoutineToClass(UDailyRoutine_SC_NOV_Ghorim_1310_Sleepy); }\n"
             "                }\n"),
            (CONV + "Conversation_SC_GUR_CORANGAR_1202.as",
             "                if (ensure(IsValid(Ghorim))) { Ghorim.ExchangeDailyRoutineToClass(UDailyRoutine_SC_NOV_Ghorim_1310_Start); }\n",
             "                if (" + HARLOK_WORKS + " != nullptr && " + HARLOK_WORKS + ".HasSucceeded())\n"
             "                {\n"
             "                    if (ensure(IsValid(Ghorim))) { Ghorim.ExchangeDailyRoutineToClass(UDailyRoutine_SC_NOV_Ghorim_1310_Sleep); }\n"
             "                }\n"
             "                else\n"
             "                {\n"
             "                    if (ensure(IsValid(Ghorim))) { Ghorim.ExchangeDailyRoutineToClass(UDailyRoutine_SC_NOV_Ghorim_1310_Start); }\n"
             "                }\n"),
        ],
    },
    {
        "id": "brannok-journals",
        "desc": "Brannok only updates the bandit-camp journal of the camp whose quest the hero has",
        "edits": [
            (CONV + "Conversation_BC_BAN_BRANNOK_863.as", _brannok_block(_FOUND), _brannok_guarded(_FOUND)),
            (CONV + "Conversation_BC_BAN_BRANNOK_863.as", _brannok_block(_PROVED), _brannok_guarded(_PROVED)),
            (CONV + "Conversation_BC_BAN_BRANNOK_863.as", _brannok_block(_MAGES), _brannok_guarded(_MAGES)),
        ],
    },
    {
        "id": "merdarion-teach-card",
        "desc": "Merdarion's \"teaches scroll crafting\" card entry unlocks when he agrees to teach, not on his first \"sod off\"",
        "edits": [
            (CONV + "Conversation_NC_KDW_MERDARION_602.as",
             "                GetCharacter(n\"Hero\").UnlockDocumentSegment(Document::UDocument_Glossary_NC_KDW_MERDARION, Document::UDocumentSegment_Glossary_NC_KDW_MERDARION_Teach);\n",
             ""),
            (CONV + "Conversation_NC_KDW_MERDARION_602.as",
             "                Merdarion.AI.Say(LocText(\"TEXT_WIP_CDCKZPD_20241107_135955\"));\n",
             "                Merdarion.AI.Say(LocText(\"TEXT_WIP_CDCKZPD_20241107_135955\"));\n"
             "                GetCharacter(n\"Hero\").UnlockDocumentSegment(Document::UDocument_Glossary_NC_KDW_MERDARION, Document::UDocumentSegment_Glossary_NC_KDW_MERDARION_Teach);\n"),
        ],
    },
    {
        "id": "teacher-cards",
        "desc": "Lee's and Cor Angar's \"teacher\" card entries unlock when they agree to train the hero, not when they refuse",
        "edits": [
            (CONV + "Conversation_NC_SLD_LEE_700.as",
             "                GetCharacter(n\"Hero\").UnlockDocumentSegment(Document::UDocument_Glossary_NC_SLD_LEE, Document::UDocumentSegment_Glossary_NC_SLD_LEE_Teacher);\n",
             ""),
            (CONV + "Conversation_NC_SLD_LEE_700.as",
             "                        Lee.AI.Say(LocText(\"TEXT_WIP_JGNROOD_20241111_144733\"));\n",
             "                        Lee.AI.Say(LocText(\"TEXT_WIP_JGNROOD_20241111_144733\"));\n"
             "                        GetCharacter(n\"Hero\").UnlockDocumentSegment(Document::UDocument_Glossary_NC_SLD_LEE, Document::UDocumentSegment_Glossary_NC_SLD_LEE_Teacher);\n"),
            (CONV + "Conversation_SC_GUR_CORANGAR_1202.as",
             "                GetCharacter(n\"Hero\").UnlockDocumentSegment(Document::UDocument_Glossary_SC_GUR_CORANGAR, Document::UDocumentSegment_Glossary_SC_GUR_CORANGAR_Teach);\n",
             ""),
            (CONV + "Conversation_SC_GUR_CORANGAR_1202.as",
             "                    CorAngar.AI.Say(LocText(\"TEXT_WIP_JGNROOD_20241111_140546\"));\n",
             "                    CorAngar.AI.Say(LocText(\"TEXT_WIP_JGNROOD_20241111_140546\"));\n"
             "                    GetCharacter(n\"Hero\").UnlockDocumentSegment(Document::UDocument_Glossary_SC_GUR_CORANGAR, Document::UDocumentSegment_Glossary_SC_GUR_CORANGAR_Teach);\n"),
        ],
    },
    {
        "id": "guard-welcome-banished",
        "desc": "Bloodwyn and Fletcher no longer welcome the hero to the guards after the Fire Mages' massacre",
        "edits": [
            (CONV + "Conversation_OCR_GRD_BLOODWYN_233.as",
             "                return Hero != nullptr && Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_OldCamp_Guard);\n",
             "                return G1R.FireMagesDead == 0 && Hero != nullptr && Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_OldCamp_Guard);\n"),
            (CONV + "Conversation_OC_GRD_FLETCHER_255.as",
             "                return Hero != nullptr && Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_OldCamp_Guard);\n",
             "                return G1R.FireMagesDead == 0 && Hero != nullptr && Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_OldCamp_Guard);\n"),
        ],
    },
    {
        "id": "bartholo-teleport-card",
        "desc": "Bartholo's card gets its \"he was waiting to kill me\" entry when he ambushes the hero",
        "edits": [(
            CONV + "Conversation_OC_EBR_BARTHOLO_106.as",
            "                Bartholo.AI.StartAttackingImmediately(Hero);\n",
            "                GetCharacter(n\"Hero\").UnlockDocumentSegment(Document::UDocument_Glossary_OC_EBR_BARTHOLO, Document::UDocumentSegment_Glossary_OC_EBR_BARTHOLO_Teleport);\n"
            "                Bartholo.AI.StartAttackingImmediately(Hero);\n", 2,
        )],
    },
]

# --- 1.0.9: further fixes ---
QUENTIN_OLD = "GetCharacter(n\"BC_BAN_QUENTIN\")"
QUENTIN_NEW = "GetCharacter(n\"BC_BAN_Quentin_858\")"
VOICE = "Story\\G1R\\GenericVoiclines.as"


def _greeting(tag, example, me_check, other_check):
    # each greeting's CanBeSaidNow, anchored on its tag (the same return line occurs in other voicelines)
    head = (f"            default VoicelineTag = GameplayTag::Sound_Voice_Address_Greeting_{tag};\n"
            f"            default ExampleText = \"{example}\";\n            \n"
            "            UFUNCTION(BlueprintOverride)\n"
            "            bool CanBeSaidNow(const AGothicCharacterState Me, const AGothicCharacterState Other, FGenericVoicelineRequestContext Context) const\n"
            "            {\n")
    old = head + f"                return Me != nullptr && {me_check};\n"
    new = head + f"                return Me != nullptr && {me_check}\n                    && Other != nullptr && ({other_check});\n"
    return (VOICE, old, new)


FIXES += [
    {
        "id": "quentin-name",
        "desc": "Quentin's death is noticed: the Swamp Camp bandit quest, Lee and Thorus looked him up under a name no character has",
        # his unique name is BC_BAN_Quentin_858; "BC_BAN_QUENTIN" found nobody, so the Swamp Camp quest never failed
        # when the camp was already dead and the "Quentin is dead" branches never ran
        "edits": [
            ("Story\\G1R\\Quest\\Quest_SwampCamp_SCCHAPTER3_SCBANDITSCAMP.as", QUENTIN_OLD, QUENTIN_NEW),
            (CONV + "Conversation_NC_SLD_LEE_700.as", QUENTIN_OLD, QUENTIN_NEW),
            (CONV + "Conversation_OC_GRD_THORUS_200.as", QUENTIN_OLD, QUENTIN_NEW),
        ],
    },
    {
        "id": "camp-greetings",
        "desc": "Camp greetings (\"For Gomez!\", \"Awaken!\", the mage greeting) only go to members of the speaker's own side",
        # they checked only the speaker's guild, so templars greeted a New Camp hero with "Awaken, brother"
        "edits": [
            _greeting("Mage", "For the honor of Magic!", "Me.IsTrulyPartOfGuild(GameplayTag::Guild_Human_OldCamp_FireMage)",
                      "Other.IsTrulyPartOfGuild(GameplayTag::Guild_Human_OldCamp_FireMage) || Other.IsTrulyPartOfGuild(GameplayTag::Guild_Human_NewCamp_WaterMage)"),
            _greeting("OC", "For Gomez!", "Me.IsTrulyPartOfGuild(GameplayTag::Guild_Human_OldCamp)",
                      "Other.IsTrulyPartOfGuild(GameplayTag::Guild_Human_OldCamp)"),
            _greeting("Sect", "Awaken!", "Me.IsTrulyPartOfGuild(GameplayTag::Guild_Human_SwampCamp)",
                      "Other.IsTrulyPartOfGuild(GameplayTag::Guild_Human_SwampCamp)"),
        ],
    },
]

# --- 1.0.9: Bartholo's chapel guards, Xardas' demon ---
CONV = "Story\\G1R\\Conversation\\"
BARTHOLO = CONV + "Conversation_OC_EBR_BARTHOLO_106.as"
XDEMON = CONV + "Conversation_XT_XARDASDEMON.as"
# the guards whose post-Sunken-Tower ("_Ot") routine puts them in the Fire Mages' chapel with Bartholo
CHAPEL_GUARDS = ("OC_GRD_GUARD05_220", "OC_GRD_GUARD06_221", "OC_GRD_GUARD11_227")


def _join_attack(name):
    g = f'GetCharacter(n"{name}")'
    return f"                if (IsValid({g}) && !{g}.IsDead() && IsValid({g}.AI)) {{ {g}.AI.StartAttackingImmediately(Hero); }}\n"


FIXES += [
    {
        "id": "bartholo-chapel-guards",
        "desc": "The guards in the Fire Mages' chapel join Bartholo's \"Get him!\"",
        "edits": [(
            BARTHOLO,
            "                Bartholo.AI.StartAttackingImmediately(Hero);\n"
            "                DC(int64(0xa01db6987b8062d), EConversationDebugInfo::Done);\n",
            "                Bartholo.AI.StartAttackingImmediately(Hero);\n"
            "                DC(int64(0xa01db6987b8062d), EConversationDebugInfo::Done);\n"
            + "".join(_join_attack(n) for n in CHAPEL_GUARDS), 2,
        )],
    },
    {
        "id": "xardasdemon-masterhow",
        "desc": "Xardas' demon can be asked about Xardas (and takes the hearts) even if his forced greeting never played",
        "edits": [(
            XDEMON,
            "            default Rules.AllowIfCharacterHasKnowledgeOf(UChoiceXardasdemonIntro);\n"
            "            default Rules.HideIfKnows(UChoiceXardasdemonMasterhow);\n",
            "            default Rules.HideIfKnows(UChoiceXardasdemonMasterhow);\n"
            "            \n"
            "            // the greeting's own condition instead of \"greeting heard\"\n"
            "            UFUNCTION(BlueprintOverride)\n"
            "            bool IsVisible() const\n"
            "            {\n"
            "                return Quest::NewCamp_NCCHAPTER4_FINDXARDAS != nullptr && Quest::NewCamp_NCCHAPTER4_FINDXARDAS.HasBeenStarted();\n"
            "            }\n",
        )],
    },
]

# --- 1.0.9: further fixes ---
FIXES += [
    {
        "id": "gomez-stage-invulnerable",
        "desc": "Gomez's In Extremo stage invulnerability ends with chapter 2 even when the concert-completed value was never saved",
        # the region trait keeps State_Invulnerable on Gomez until the world value InExtremo_Concert_Completed
        # is saved; Cor Kalom's chapter 2 end (InExtremoChapterEnd) only saves it when it finds the stage manager
        "edits": [(
            "Gameplay\\Environment\\StageManager\\RegionTrait_StageGomezInvulnerable.as",
            "        if(IsConcertCompleted())\n            return false;\n",
            "        if(IsConcertCompleted())\n            return false;\n"
            "#ifdef WITH_STORY_G1R\n"
            "        if(G1R::UStoryG1R::Get() != nullptr && G1R::UStoryG1R::Get().HasReachedChapter(3))\n"
            "            return false;\n"
            "#endif\n",
        )],
    },
    {
        "id": "lester-deed-fallback",
        "desc": "Lester still offers the land deed when both of his fortress deed talks were skipped",
        # the deed only comes from forced talks that need the fortress quest running and the library objective
        # open (226336: focus in hand; 96120: secret door open); handing the focus to Saturas first loses both
        "edits": [(
            CONV + "Conversation_SC_NOV_LESTER.as",
            "        class UChoiceLester96120 : UTopic_Hero__SC_NOV_LESTER\n",
            "        class UChoiceLesterUPDeed : UTopic_Hero__SC_NOV_LESTER\n"
            "        {\n"
            "            default DebugId = int64(0x5550000000000053);\n"
            "            default Caption = FText::FromString(\"[Forced Conversation]\");\n"
            "            default PriorityRank = -1;\n"
            "            default ForceSettings.ApproachBy = EConversationForceWalk::None;\n"
            "            \n"
            "            default Rules.HideIfKnows(UChoiceLesterUPDeed);\n"
            "            \n"
            "            UFUNCTION(BlueprintOverride)\n"
            "            bool IsVisible() const\n"
            "            {\n"
            "                // the deed offer was heard already (deal or not)\n"
            "                if (Hero == nullptr || Hero.HasListenedTo(LocText(\"PC_PSIONIC_STORY_INFO_05_02\")))\n"
            "                    return false;\n"
            "                \n"
            "                // only once the focus was found or handed to Saturas\n"
            "                if (!(Quest::SwampCamp_SCCHAPTER3_FORTRESS_FORTRESS_OBJ_FINDFOCUS != nullptr && Quest::SwampCamp_SCCHAPTER3_FORTRESS_FORTRESS_OBJ_FINDFOCUS.HasSucceeded()) && !Hero.HasListenedTo(LocText(\"INFO_SATURAS_BRINGFOCUS3_15_01\")))\n"
            "                    return false;\n"
            "                \n"
            "                // Lester's own talk with the focus in hand (226336) can still come\n"
            "                if (Quest::SwampCamp_SCCHAPTER3_FORTRESS != nullptr && Quest::SwampCamp_SCCHAPTER3_FORTRESS.IsRunning() && Quest::SwampCamp_SCCHAPTER3_FORTRESS_FORTRESS_OBJ_LIBRARY != nullptr && !Quest::SwampCamp_SCCHAPTER3_FORTRESS_FORTRESS_OBJ_LIBRARY.HasSucceeded() && Hero.HasItem(UItMs_Focus_03, 1, 0))\n"
            "                    return false;\n"
            "                \n"
            "                return true;\n"
            "            }\n"
            "            \n"
            "            UFUNCTION(BlueprintOverride)\n"
            "            void Act()\n"
            "            {\n"
            "                // If you have a minute, I also found something else that ...\n"
            "                Lester.AI.Say(LocText(\"TEXT_WIP_SSOSVZF_20240506_155332_1609\"));\n"
            "                Subdialog(\n"
            "                    UTopic_Lester_96509\n"
            "                );\n"
            "            }\n"
            "        }\n"
            "        \n"
            "        \n"
            "        class UChoiceLester96120 : UTopic_Hero__SC_NOV_LESTER\n",
        )],
    },
]

FIXES += [
    {
        "id": "stone-materials-after-pay",
        "desc": "After paying Stone the 1000 ore, \"About the materials\" no longer stays open (it let you pay or hand in again and restart the mace)",
        # PAY and GETMATERIALS are separate optional objectives; paying never closes GETMATERIALS, and the topic only checked that one
        "edits": [(CONV + "Conversation_OCR_GRD_STONE_219.as",
            "                return Quest::SwampCamp_SCCHAPTER3_FORGEDRIVALRIES_2_FORGEDRIVALRIES_2_OBJ_GETMATERIALS != nullptr && Quest::SwampCamp_SCCHAPTER3_FORGEDRIVALRIES_2_FORGEDRIVALRIES_2_OBJ_GETMATERIALS.IsRunning();\n",
            "                return Quest::SwampCamp_SCCHAPTER3_FORGEDRIVALRIES_2_FORGEDRIVALRIES_2_OBJ_GETMATERIALS != nullptr && Quest::SwampCamp_SCCHAPTER3_FORGEDRIVALRIES_2_FORGEDRIVALRIES_2_OBJ_GETMATERIALS.IsRunning()\n"
            "                    && !(Quest::SwampCamp_SCCHAPTER3_FORGEDRIVALRIES_2_FORGEDRIVALRIES_2_OBJ_PAY != nullptr && Quest::SwampCamp_SCCHAPTER3_FORGEDRIVALRIES_2_FORGEDRIVALRIES_2_OBJ_PAY.HasSucceeded());\n",
        )],
    },
]

SF = "Story\\Support\\G1R\\StoryFunctions.as"
T19 = 'AGothicCharacterState::FindByUniqueName(n"SC_TPL_Templar19_1425")'
DISTRACT = "Quest::SwampCamp_SCCHAPTER3_KALOMEXPERIMENTS_KALOMEXPERIMENTS_OBJ_DISTRACT"
# AfterSaturasFocusCompleted sends these to *_WaitYard; FireMagesCinematic never moves them back
YARD = ["OCR_GRD_Skip_211", "OC_GRD_Guard15_231", "OC_GRD_Guard26_252", "OC_GRD_Guard16_232",
        "OC_GRD_Guard09_225", "OC_GRD_Guard11_227", "OC_EBR_Bartholo_106"]
MILTEN_ANCHOR = ("    if(IsValid(FCharacterUniqueName(n\"OC_KDF_Milten\").NPCState))\n"
                 "    {\n"
                 "        FCharacterUniqueName(n\"OC_KDF_Milten\").NPCState.SetTrueGuild(UGE_Guild_None);\n")

def _yard_back(name):
    s = 'FCharacterUniqueName(n"%s").NPCState' % name
    return ("    if(IsValid(%s) && %s.HasAssignedDailyRoutine(UDailyRoutine_%s_WaitYard::StaticClass()))\n"
            "        %s.ExchangeDailyRoutineToClass(UDailyRoutine_%s_Start::StaticClass());\n") % (s, s, name, s, name)

FIXES += [
    {
        "id": "grim-petty-fight",
        "desc": "Grim's second ambush (\"Shut up and fight\") is a brawl like his first, so watching guards don't count it as assault",
        "edits": [(CONV + "Conversation_OC_VLK_GRIM_580.as",
                   ".AI.StartAttackingImmediately(Hero);",
                   ".AI.StartPettyFightWeaponToDeath(Hero);", 3)],
    },
    {
        "id": "firemages-yard-guards",
        "desc": "The guards and Bartholo told to wait in the castle yard for the Fire Mages go back to their posts after the massacre",
        "edits": [(SF, MILTEN_ANCHOR, "".join(_yard_back(n) for n in YARD) + MILTEN_ANCHOR)],
    },
    {
        "id": "mud-stops-escort-talk",
        "desc": "Mud stops his orc graveyard escort chatter once he stays with Kalom's people",
        "edits": [(CONV + "Conversation_OC_VLK_MUD_574.as",
                   "                G1R.Mud_Stay_Kalomists = FInGameTime::Now();\n",
                   "                G1R.Mud_Stay_Kalomists = FInGameTime::Now();\n"
                   "                G1R.Mud_OrcGraveyard = 0;\n")],
    },
    {
        "id": "kalomexperiments-templar19-dead",
        "desc": "Point of No Return: if the templar guarding the novices is dead, Viran leads the escape without the distraction talk",
        "edits": [(CONV + "Conversation_SC_NOV_VIRAN_1302.as",
                   "                return G1R.GuardDistraction >= 3;\n",
                   "                return G1R.GuardDistraction >= 3 || (" + DISTRACT + " != nullptr && " + DISTRACT + ".IsRunning() && "
                   + T19 + " != nullptr && " + T19 + ".IsEveryoneOfThisKindDead());\n")],
    },
]

I20 = " " * 20

def _joint_edits(npc, n):
    f = CONV + "Conversation_Generic_AboutCamp_%s.as" % npc
    x = "Generic_AboutCamp_%s" % npc
    give = ("%sif (Hero.HasItem(UItMi_Joint_01, 1, 0))\n"
            "%s    Hero.AI.GiveItemTo(%s, UItMi_Joint_01, 1);\n"
            "%selse if (Hero.HasItem(UItMi_Joint_02, 1, 0))\n"
            "%s    Hero.AI.GiveItemTo(%s, UItMi_Joint_02, 1);\n"
            "%selse\n"
            "%s    Hero.AI.GiveItemTo(%s, UItMi_Joint_03, 1);\n") % (I20, I20, x, I20, I20, x, I20, I20, x)
    return [
        # the buyer already has one: any of the three kinds (else he would buy again after a Joint_02/03)
        (f, "%s != nullptr && %s.HasItem(UItMi_Joint_01, 1, 0))\n                    return false;" % (x, x),
            "%s != nullptr && (%s.HasItem(UItMi_Joint_01, 1, 0) || %s.HasItem(UItMi_Joint_02, 1, 0) || %s.HasItem(UItMi_Joint_03, 1, 0)))\n                    return false;" % (x, x, x, x), n),
        (f, "if (Hero != nullptr && Hero.HasItem(UItMi_Joint_01, 1, 0))\n                {",
            "if (Hero != nullptr && (Hero.HasItem(UItMi_Joint_01, 1, 0) || Hero.HasItem(UItMi_Joint_02, 1, 0) || Hero.HasItem(UItMi_Joint_03, 1, 0)))\n                {", n),
        (f, I20 + "Hero.AI.GiveItemTo(%s, UItMi_Joint_01, 1);\n" % x, give, n),
    ]

SHRINK_DONE = 'Hero.HasListenedTo(LocText("TEXT_WIP_WZNXFNE_20240508_144632_2785"))'  # Milten: "it worked! Here, take it" (shrink scroll)
JOINOC_RUN = "Quest::OldCamp_OCCHAPTER1_JOINOC != nullptr && Quest::OldCamp_OCCHAPTER1_JOINOC.IsRunning()"

FIXES += [
    {
        "id": "saturas-troll-trick",
        "desc": "Handing Saturas the canyon focus, the hero only credits Milten's trick if Milten actually made the shrink scroll",
        "edits": [
            (CONV + "Conversation_NC_KDW_SATURAS_600.as",
             "                DC(int64(0xf920f4862ea37c9b), EConversationDebugInfo::Executing);\n",
             "                if (Hero != nullptr && %s)\n                {\n" % SHRINK_DONE
             + "                DC(int64(0xf920f4862ea37c9b), EConversationDebugInfo::Executing);\n"),
            (CONV + "Conversation_NC_KDW_SATURAS_600.as",
             "                DC(int64(0xf920f4862ea37c9d), EConversationDebugInfo::Done);\n",
             "                DC(int64(0xf920f4862ea37c9d), EConversationDebugInfo::Done);\n                }\n"),
        ],
    },
    {
        "id": "ian-queen-thanks-ch2",
        "desc": "Ian thanks the hero for clearing the crawler tunnel only in chapter 2, not whenever the hero carries a queen egg later",
        "edits": [(CONV + "Conversation_OM_STT_IAN_301.as",
                   "                if (Hero != nullptr && !Hero.HasItem(UItAt_Crawlerqueen, 1, 0))\n                    return false;\n",
                   "                if (Hero != nullptr && !Hero.HasItem(UItAt_Crawlerqueen, 1, 0))\n                    return false;\n"
                   "                \n                if (G1R != nullptr && G1R.HasReachedChapter(3))\n                    return false;\n")],
    },
    {
        "id": "drax-escort-no-diego",
        "desc": "Drax offers the New Camp escort to any unaffiliated hero, not only one who took Diego's Old Camp quest",
        "edits": [(CONV + "Conversation_NC_ORG_DRAX_819.as",
                   JOINOC_RUN + " && Hero != nullptr && !Hero.HasListenedTo",
                   "((" + JOINOC_RUN + ") || (Hero != nullptr && Hero.IsTrulyPartOfGuild(GameplayTag::Guild_None))) && Hero != nullptr && !Hero.HasListenedTo",
                   4)],
    },
    {
        "id": "melvin-back-after-dusty",
        "desc": "Melvin stops waiting for Dusty by Kadar's spot and goes back to the sermons once Dusty has joined the Brotherhood",
        "edits": [(CONV + "Conversation_SC_GUR_BAALTONDRAL_1203.as",
                   "                Dusty.ExchangeDailyRoutineToClass(UDailyRoutine_OC_VLK_Dusty_524_Prepareritual);\n",
                   "                Dusty.ExchangeDailyRoutineToClass(UDailyRoutine_OC_VLK_Dusty_524_Prepareritual);\n"
                   "                AGothicCharacterState UP_Melvin = GetCharacter(n\"SC_VLK_Melvin_582\");\n"
                   "                if (IsValid(UP_Melvin) && UP_Melvin.HasAssignedDailyRoutine(UDailyRoutine_SC_VLK_Melvin_582_WaitDusty))\n"
                   "                    UP_Melvin.ExchangeDailyRoutineToClass(UDailyRoutine_SC_VLK_Melvin_582_Start);\n")],
    },
]
FIXES += [
    {
        "id": "diego-joinanalyze-after-audience",
        "desc": "Diego's \"How is my reputation in the camp?\" hides once he has sent the hero to Gomez (it re-ran the whole rating and restarted Thorus' objective)",
        "edits": [(
            CONV + "Conversation_OC_STT_DIEGO.as",
            "                if (/* Skip: is_equal_to */ false)\n                    return false;\n",
            "                if (G1R.Diego_GomezAudience != 0)\n                    return false;\n",
        )],
    },
    {
        "id": "umakhal-stops-watching",
        "desc": "Once Umakhal stops watching the hero after Ur-Nazkrog's trial, \"I challenge you to a duel\" / \"Will you never stop following me?\" are gone",
        "edits": [
            (CONV + "Conversation_OW_OPS_UMAKHAL_2402.as",
             "            default Caption = LocText(\"TEXT_WIP_CHKWYUI_20240711_173545\");\n            default PriorityRank = 3;\n",
             "            default Caption = LocText(\"TEXT_WIP_CHKWYUI_20240711_173545\");\n            default PriorityRank = 3;\n"
             "            \n            default Rules.HideIfKnows(UChoiceUmakhal102625);\n"),
            (CONV + "Conversation_OW_OPS_UMAKHAL_2402.as",
             "            default Caption = LocText(\"TEXT_WIP_CHKWYUI_20240711_173736\");\n            default PriorityRank = 3;\n",
             "            default Caption = LocText(\"TEXT_WIP_CHKWYUI_20240711_173736\");\n            default PriorityRank = 3;\n"
             "            \n            default Rules.HideIfKnows(UChoiceUmakhal102625);\n"),
        ],
    },
    {
        "id": "thorus-yberion-errand",
        "desc": "Thorus' \"I'm on an errand for Y'Berion\" (castle access by the Brotherhood amulet) is only offered while the almanac errand is running",
        "edits": [(
            CONV + "Conversation_OC_GRD_THORUS_200.as",
            "                if (Hero != nullptr && !Hero.HasItem(UItAt_Amulet_Brotherhood, 1, 0))\n                    return false;\n",
            "                if (Hero != nullptr && !Hero.HasItem(UItAt_Amulet_Brotherhood, 1, 0))\n                    return false;\n"
            "                \n"
            "                if (Quest::SwampCamp_SCCHAPTER2_BOOK != nullptr && !Quest::SwampCamp_SCCHAPTER2_BOOK.IsRunning())\n"
            "                    return false;\n",
        )],
    },
]

# arena and training duels
MFS = "AI\\States\\FightAI\\ManagedFightSubsystem.as"

FIXES += [
    {
        "id": "training-fight-leave",
        "desc": "Arena and training duels end properly: the duel opponent no longer freezes after sheathing his weapon",
        # LeaveManagedFight is shared by LeavePettyFight and LeaveTrainingFight but checks and removes PettyGroups[GroupIndex]
        # with an index into the training list: out of range when no brawl is running (script error, the caller stops),
        # else it checks/removes an unrelated brawl. Callers: AIState_ClaimVictory/AcceptDefeat (before State_Done)
        # and the training enemy modifier's Tick.
        "edits": [(
            MFS,
            "        // Petty fight is still ongoing\n"
            "        if (IsViableGroup(PettyGroups[GroupIndex]))\n"
            "            return;\n"
            "        \n"
            "        PettyGroups.RemoveAt(GroupIndex);\n",
            "        // Petty fight is still ongoing\n"
            "        if (IsViableGroup(Groups[GroupIndex]))\n"
            "            return;\n"
            "        \n"
            "        Groups.RemoveAt(GroupIndex);\n",
        )],
    },
]

# system scripts
UNIQ = "AI\\Relationship\\PersonalRelationshipModifiers_UniqueNames.as"
SLEEP = "GAS\\Abilities\\Interact\\Sleep\\Base\\GA_Human_Sleep.as"
CAI = "AI\\CharacterAI_Gothic.as"

def _pool(key):
    return "".join(
        "\tdefault m_SleepEndedMessages.FindOrAdd(GameplayTag::Status_Dreams_Strange_%s).m_Messages.Add(LocText(\"UI_SleepEndedMessage_Strange_Ch1_%d\"));\n" % (key, n)
        for n in range(1, 6))

_WELL5_CH1 = "\tdefault m_SleepEndedMessages.FindOrAdd(GameplayTag::Status_Dreams_Strange_Ch1).m_Messages.Add(LocText(\"UI_SleepEndedMessage_Well_5\"));\n"

FIXES += [
    {
        "id": "milten-troll-neutral",
        "desc": "Milten no longer treats the Troll Canyon troll as an enemy while guiding the hero (the troll was already neutral to him)",
        # Copy-paste from URelationshipModifier_TrollAndGoblins_NeutralToMilten: the Milten->troll modifier checks
        # Other (always a troll here) for Milten's name, so it never applies and Milten keeps the static Human->Troll
        # Enemy relationship (Relationship\SpeciesRelations.as URS_Species_Human). Its twin Milten_NeutralToGoblin checks Me.
        "edits": [(
            UNIQ,
            "class URelationshipModifier_Milten_NeutralToTroll : UPersonalRelationshipModifier\n"
            "{\n"
            "    default Weight = 10.5f;\n"
            "\n"
            "    default ApplicableWhenSelfHasAnyOf.AddTag(GameplayTag::Species_Human);\n"
            "    default ApplicableWhenOtherHasAnyOf.AddTag(GameplayTag::Species_Creature_Troll);\n"
            "\n"
            "    default RelationshipTowardsOther = ERelationship::Neutral;\n"
            "\n"
            "    UFUNCTION(BlueprintOverride)\n"
            "    bool IsApplicableFor(const AGothicCharacterState Me, const AGothicCharacterState Other) const\n"
            "    {\n"
            "        if (Other.CharacterUniqueName != n\"OC_KDF_Milten\")\n",
            "class URelationshipModifier_Milten_NeutralToTroll : UPersonalRelationshipModifier\n"
            "{\n"
            "    default Weight = 10.5f;\n"
            "\n"
            "    default ApplicableWhenSelfHasAnyOf.AddTag(GameplayTag::Species_Human);\n"
            "    default ApplicableWhenOtherHasAnyOf.AddTag(GameplayTag::Species_Creature_Troll);\n"
            "\n"
            "    default RelationshipTowardsOther = ERelationship::Neutral;\n"
            "\n"
            "    UFUNCTION(BlueprintOverride)\n"
            "    bool IsApplicableFor(const AGothicCharacterState Me, const AGothicCharacterState Other) const\n"
            "    {\n"
            "        if (Me.CharacterUniqueName != n\"OC_KDF_Milten\")\n",
        )],
    },
    {
        "id": "sleep-dreams-ch1",
        "desc": "Chapter 1 sleep messages now include the chapter 1 strange-dream lines (they were filed under chapter 2)",
        # The CHAPTER 1 POOL block adds the five Strange_Ch1 messages under the Status_Dreams_Strange_Ch2 key, so the
        # chapter 1 pool only has the five 'slept well' lines and chapter 2 gets the Ch1 lines twice.
        "edits": [(
            SLEEP,
            _WELL5_CH1 + _pool("Ch2"),
            _WELL5_CH1 + _pool("Ch1"),
        )],
    },
]

# arena duels, follow-up
FIXES += [
    {
        "id": "gorhanis-lose-flag",
        "desc": "Losing the arena duel to Gor Hanis is reported to Scatty as a loss, and also closes the duel for a hero in a guild",
        # 157958 (Gor Hanis won) set GorHanis_Win, which nothing else sets on a loss: Scatty praised the win and
        # succeeded his objective. Its guild-hero branch left the duel open (Charged 1, Kirgo/Kharim on _Wait).
        "edits": [
            (CONV + "Conversation_SC_TPL_GORHANIS_1422.as",
             "                    G1R.GorHanis_Win = 1;\n",
             "                    G1R.GorHanis_Lose = 1;\n"),
            (CONV + "Conversation_SC_TPL_GORHANIS_1422.as",
             "                else\n                {\n                    \n"
             "                    Other.Remember(n\"choice_gor hanis_157958_exit_2\");\n",
             "                else\n                {\n"
             "                    GorHanis.ExchangeDailyRoutineToClass(UDailyRoutine_SC_TPL_GorHanis_1422_Start);\n"
             "                    GorHanis.MakeLootable();\n"
             "                    if (ensure(IsValid(Kirgo))) { Kirgo.ExchangeDailyRoutineToClass(UDailyRoutine_OC_GRD_Kirgo_251_Start); }\n"
             "                    if (ensure(IsValid(Kharim))) { Kharim.ExchangeDailyRoutineToClass(UDailyRoutine_OC_SLD_Kharim_729_Start); }\n"
             "                    G1R.GorHanis_Charged -= 1;\n"
             "                    G1R.GorHanis_Lose = 1;\n"
             "                    \n"
             "                    Other.Remember(n\"choice_gor hanis_157958_exit_2\");\n"),
        ],
    },
]

FIXES += [
    {
        "id": "xardas-rune-circle-warning",
        "desc": "Xardas warns a hero below the sixth circle that the Uriziel rune needs it before he removes it from the sword",
        # The original condition (Gothic: hero's mage talent below 6) became "/* Skip: has_talent */ false", so the
        # warning never played; UItAr_Rune_UrizielWaveOfDeath has RequiredMagicCircleLevel = 6 (Items/Runes.as).
        "edits": [(
            CONV + "Conversation_XT_DMB_XARDAS_404.as",
            "                if (/* Skip: has_talent */ false)\n",
            "                if (Hero != nullptr && !Hero.HasLearnedSkill(UGE_Skill_Mage_Circle_6))\n",
        )],
    },
]
FIXES += [
    {
        "id": "convoy-digger37-rest",
        "desc": "During the convoy raid, digger 37 rests at his own spot instead of walking over to digger 36's",
        # ClearPathForConvoy teleports him to FP_OM_REST_03 (his own _Rest spot) but gives him Digger36's _Rest (FP_OM_REST_01)
        "edits": [(
            SF,
            "TeleportToWaypointAndExchangeDailyRoutineToClass(UDailyRoutine_OM_VLK_Digger36_1051N_Rest, n\"FP_OM_REST_03\");",
            "TeleportToWaypointAndExchangeDailyRoutineToClass(UDailyRoutine_OM_VLK_Digger37_1052N_Rest, n\"FP_OM_REST_03\");",
        )],
    },
]

# Shifroval #892 (2026-11-10)
GORN = CONV + "Conversation_NC_SLD_Gorn_699.as"
_NO_SHAMAN = ("Quest::ValleyOfMines_VoMCHAPTER4_FINDORCSHAMAN != nullptr"
              " && !Quest::ValleyOfMines_VoMCHAPTER4_FINDORCSHAMAN.HasBeenStarted()")
_HEARD_SATURAS = "Rules.RequireCharacterHasListenedTo(n\"HERO\", LocText(\"INFO_SATURAS_MURDER_14_05\"), int64(%s));\n            \n"

def _gorn_visible(db_id):
    # the topic's DB line keeps the vanilla expression; only the return gains the chapter 4 check
    tail = "%s);\n                }\n                \n                return " % _NO_SHAMAN
    return (GORN, "DB(int64(%s), %s%s;\n" % (db_id, tail, _NO_SHAMAN),
            "DB(int64(%s), %sG1R.FireMagesDead > 0 && %s;\n" % (db_id, tail, _NO_SHAMAN))

FIXES += [
    {
        "id": "gorn-freemine-before-saturas",
        "desc": "In chapter 4 Gorn talks about the lost mine before the hero has seen Saturas, as his own lines assume",
        # Guardnc (forced) and Freemine needed Saturas' MURDER_14_05 heard, yet Guardnc ends with "shouldn't you be
        # talking to Saturas? If you need me, look farther down the mountain path" (text from the localization cache).
        # Now from the Fire Mages' death on. The line itself stays: it also says where Gorn will stand, and after
        # Saturas it is only heard by a hero who walked past Gorn first.
        # Gorn and Cord take their mine posts at Xardas' ACCEPT talk (XARDAS_404.as:1021-1024), unchanged.
        "edits": [
            (GORN, "            default " + _HEARD_SATURAS % "0xa09d6bcc2e7659b", ""),
            (GORN, "            default " + _HEARD_SATURAS % "0xa09d6bcc2e76592", ""),
            _gorn_visible("0xe449908c8b4f4d85"),
            _gorn_visible("0xa09d6bcc2e76593"),
        ],
    },
    {
        "id": "quentin-mage-story-card",
        "desc": "Quentin's card gets its \"why he hates mages\" entry when he tells the story (nothing unlocked it)",
        # found by scanning all 1565 document segments for ones no script names (2026-11-10)
        "edits": [(
            CONV + "Conversation_BC_BAN_QUENTIN_858.as",
            "                Quentin.AI.Say(LocText(\"TEXT_WIP_BSWYRII_20250113_135351\"));\n",
            "                Quentin.AI.Say(LocText(\"TEXT_WIP_BSWYRII_20250113_135351\"));\n"
            "                GetCharacter(n\"Hero\").UnlockDocumentSegment(Document::UDocument_Glossary_BC_BAN_QUENTIN, Document::UDocumentSegment_Glossary_BC_BAN_QUENTIN_HateMagesExplanation);\n",
        )],
    },
    {
        "id": "oldcamp-mages-house-entry-fallback",
        "desc": "The Old Camp card's Fire Mages entry also unlocks from chapter 4 by entering their house",
        # Shifroval #913: the permission the entry waits for is only given to a Shadow hero (Milten's forced talk,
        # Rodriguez's door talk), so heroes of the other camps could never get the entry
        "edits": [(
            "Story\\G1R\\Quest\\Quest_Locations_OldCampGlossary_OldCampEntry2.as",
            "                return G1R.FireMagesPermission != 0;\n",
            "                if (G1R.FireMagesPermission != 0)\n"
            "                    return true;\n"
            "                AGothicCharacterState UPHero = GetCharacter(n\"HERO\");\n"
            "                return G1R.HasReachedChapter(4) && UPHero != nullptr && UPHero.HasEverEnteredArea(GameplayTag::Area_OldCamp_Castle_Room_FireMagesBuilding);\n",
        )],
    },
    {
        "id": "tochurnagg-fury-card",
        "desc": "To-Churnagg\'s card gets its \"insisted on a fight\" entry when he attacks at the temple (nothing unlocked it)",
        # the entry is the twin of "Discussion" for the temple talk that ends in his attack; its text also names
        # Ur-Nazkrog, who is not in that talk (the game's wording, left as it is)
        "edits": [(
            CONV + "Conversation_OW_OWR_TOCHURNAGG_2403.as",
            "                GetCharacter(n\"Hero\").UnlockDocumentSegment(Document::UDocument_CH5_ACCESSSLEEPERTEMPLE, Document::UDocumentSegment_CH5_ACCESSSLEEPERTEMPLE_StealthCompleted);\n",
            "                GetCharacter(n\"Hero\").UnlockDocumentSegment(Document::UDocument_CH5_ACCESSSLEEPERTEMPLE, Document::UDocumentSegment_CH5_ACCESSSLEEPERTEMPLE_StealthCompleted);\n"
            "                GetCharacter(n\"Hero\").UnlockDocumentSegment(Document::UDocument_Glossary_OW_OWR_TOCHURNAGG, Document::UDocumentSegment_Glossary_OW_OWR_TOCHURNAGG_Fury);\n",
        )],
    },
    {
        "id": "quentin-mage-question",
        "desc": "Quentin's \"What's your problem with mages?\" only shows where it fits: after his insult to a "
                "New Camp hero or after Brannok's warning, no longer after his Old Camp greeting",
        # Shifroval #126/#916: the Old Camp intro line (..._145010, "we're not actively recruiting") never mentions
        # mages. Brannok's "Quentin doesn't like mages" (..._004332) only goes to a hero who looks like a mage.
        "edits": [(
            CONV + "Conversation_BC_BAN_QUENTIN_858.as",
            "                if (Hero != nullptr && Hero.HasListenedTo(LocText(\"TEXT_WIP_BSWYRII_20250113_145010\")))\n",
            "                if (Hero != nullptr && Hero.HasListenedTo(LocText(\"TEXT_WIP_AKGBIDI_20250130_004332\")))\n",
        )],
    },
    {
        "id": "lee-twohanded-demon-summoner",
        "desc": "Lee still teaches two-handed weapons after Xardas has taught the hero the sixth circle",
        # Steam thread 567050723274220048 (MrKuper): Xardas' sixth circle sets the hero's true guild to
        # DemonSummoner (XARDAS_404.as:2252). Lee's "Can you train me?" accepts that guild (LEE_700.as:84),
        # but both two-hander lessons only checked the New Camp guild, so they vanished
        "edits": [(
            CONV + "Conversation_NC_SLD_LEE_700.as",
            "                if (Hero != nullptr && !Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_NewCamp))\n",
            "                if (Hero != nullptr && !Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_NewCamp) && !Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_DemonSummoner))\n",
            2,
        )],
    },
    {
        "id": "thorus-amulet-after-joining-nc",
        "desc": "Thorus lets a New Camp hero in with Cronos' amulet even if he was shown an amulet before joining",
        # Steam thread 738188080312295891 (MaT3x): joining the New Camp clears Thorus' castle permission
        # but not Thorus_AmuletShown, and both amulet topics (THORUS_200.as:1654, 2509) need it at 0,
        # so a hero who got in with Y'Berion's amulet earlier could never use Cronos' amulet
        "edits": [(
            CONV + "Conversation_NC_ORG_LARES_801.as",
            "                G1R.Thorus_Permission_Exterior = 0;\n",
            "                G1R.Thorus_Permission_Exterior = 0;\n"
            "                G1R.Thorus_AmuletShown = 0;\n",
        )],
    },
    {
        "id": "overheard-lines-in-earshot",
        "desc": "Lines meant to be overheard start within earshot: Velaya's and Seraphia's argument (6 m "
                "instead of 10 m around their spot), Natalia's and Myxir's remarks (7.5 m and in sight instead of 17 m)",
        # Shifroval #916: these one-time lines started through walls, so the player only saw subtitles or
        # missed them. The women's forced talk is meant to cut into the argument (the hero's "calm down" line),
        # so it is left alone; Lukor's talk with Y'Berion starts right after the hero's own talk and is left too.
        "edits": [
            (CONV + "Conversation_OC_WOC_VELAYA_108.as",
             "            default Rules.RequireCharacterCloseToWaypoint(n\"HERO\", n\"WP_Velaya_Finale\", 1000.0f, int64(0xb11e587503ea69b1));\n",
             "            default Rules.RequireCharacterCloseToWaypoint(n\"HERO\", n\"WP_Velaya_Finale\", 600.0f, int64(0xb11e587503ea69b1));\n"),
            # the game's own far range (7.5 m, the speaker has to see the hero) instead of the surrounding one
            # (17 m, any sense). A distance check in IsVisible was tried first and silenced Natalia completely
            # (probe 2026-11-11: no line at 4 m with it, line at 4 m without it).
            (CONV + "Conversation_SC_WSC_NATALIA_1207.as",
             "            default ForceSettings.RangeType = EConversationForceRangeType::SurroundingRange;\n",
             "            default ForceSettings.RangeType = EConversationForceRangeType::FarRange;\n", 4),
            (CONV + "Conversation_NC_KDW_MYXIR_601.as",
             "            default ForceSettings.RangeType = EConversationForceRangeType::SurroundingRange;\n",
             "            default ForceSettings.RangeType = EConversationForceRangeType::FarRange;\n", 2),
        ],
    },
    {
        "id": "gorn-freemine-range",
        "desc": "Gorn's chapter 4 mine talk starts from the surrounding range, so the hero does not run past him",
        "edits": [
            # Shifroval #901: at the default range (4 m, by sight, Gorn does not walk over) a hero on his way to
            # Saturas runs past him; the surrounding range (17 m, any sense) is what most forced talks use
            (GORN,
             "            default DebugId = int64(0xa09d6bcc2e7659b);\n"
             "            default Caption = FText::FromString(\"[Forced Conversation]\");;\n"
             "            default PriorityRank = -1;\n"
             "            default ForceSettings.ApproachBy = EConversationForceWalk::None;\n",
             "            default DebugId = int64(0xa09d6bcc2e7659b);\n"
             "            default Caption = FText::FromString(\"[Forced Conversation]\");;\n"
             "            default PriorityRank = -1;\n"
             "            default ForceSettings.ApproachBy = EConversationForceWalk::None;\n"
             "            default ForceSettings.RangeType = EConversationForceRangeType::SurroundingRange;\n"),
        ],
    },
    {
        "id": "kagan-join-guildless",
        "desc": "Baal Kagan only offers to help with joining the Brotherhood while the hero has not joined a camp",
        # Shifroval #944: the reward line had no guild check and showed after chapter 1 if no scrolls were taken
        "edits": [
            (CONV + "Conversation_NC_NOV_BAALKAGAN_1332.as",
             "                if (Hero != nullptr && !Hero.HasListenedTo(LocText(\"DIA_BAALKAGAN_SUCCESS_TAKESCROLLS_13_01\")))\n"
             "                    return true;\n",
             "                if (Hero == nullptr || !Hero.IsTrulyPartOfGuild(GameplayTag::Guild_None))\n"
             "                    return false;\n"
             "                \n"
             "                if (Hero != nullptr && !Hero.HasListenedTo(LocText(\"DIA_BAALKAGAN_SUCCESS_TAKESCROLLS_13_01\")))\n"
             "                    return true;\n"),
        ],
    },
    {
        "id": "lefty-water-guildless",
        "desc": "Lefty only stops the hero for his water job (\"Oy, freshie!\") while the hero has not joined a camp",
        # Shifroval #944: his forced talk calls the hero a freshie; it checked only time, a lost fight and the quest
        "edits": [
            (CONV + "Conversation_NC_ORG_LEFTY_844.as",
             "                if (Quest::NewCamp_NCCHAPTER1_CARRYWATER != nullptr && Quest::NewCamp_NCCHAPTER1_CARRYWATER.HasBeenStarted())\n"
             "                    return false;\n"
             "                \n"
             "                return true;\n",
             "                if (Quest::NewCamp_NCCHAPTER1_CARRYWATER != nullptr && Quest::NewCamp_NCCHAPTER1_CARRYWATER.HasBeenStarted())\n"
             "                    return false;\n"
             "                \n"
             "                return Hero != nullptr && Hero.IsTrulyPartOfGuild(GameplayTag::Guild_None);\n"),
        ],
    },
    {
        "id": "scorpio-refusetrain-ch4",
        "desc": "Scorpio no longer refuses to train the hero once the Fire Mages are dead and he teaches everyone",
        # Shifroval #947: the refusal only checked "not a guard", so from chapter 4 it showed next to his real crossbow topic
        "edits": [
            (CONV + "Conversation_OC_GRD_SCORPIO_205.as",
             "                return Hero != nullptr && !Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_OldCamp_Guard);\n",
             "                return Hero != nullptr && !Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_OldCamp_Guard) && G1R.FireMagesDead == 0;\n"),
        ],
    },
    {
        "id": "horatio-water-distribute",
        "desc": "Horatio only takes Lefty's water while the hand-out step runs, like the other farmers",
        # Shifroval #947: he checked the whole job (running or succeeded), so he kept the line after enough farmers had water
        "edits": [
            (CONV + "Conversation_NC_BAU_HORATIO_901.as",
             "                if (G1R.Lefty_WorkDay.IsValid() && G1R.Lefty_WorkDay.IsToday() && Quest::NewCamp_NCCHAPTER1_CARRYWATER != nullptr && Quest::NewCamp_NCCHAPTER1_CARRYWATER.HasSucceeded() && Hero != nullptr",
             "                if (G1R.Lefty_WorkDay.IsValid() && G1R.Lefty_WorkDay.IsToday() && Quest::NewCamp_NCCHAPTER1_CARRYWATER_CARRYWATER_OBJ_DISTRIBUTE != nullptr && Quest::NewCamp_NCCHAPTER1_CARRYWATER_CARRYWATER_OBJ_DISTRIBUTE.IsRunning() && Hero != nullptr"),
            (CONV + "Conversation_NC_BAU_HORATIO_901.as",
             "                if (G1R.Lefty_WorkDay.IsValid() && G1R.Lefty_WorkDay.IsToday() && Quest::NewCamp_NCCHAPTER1_CARRYWATER != nullptr && Quest::NewCamp_NCCHAPTER1_CARRYWATER.IsRunning() && Horatio != nullptr",
             "                if (G1R.Lefty_WorkDay.IsValid() && G1R.Lefty_WorkDay.IsToday() && Quest::NewCamp_NCCHAPTER1_CARRYWATER_CARRYWATER_OBJ_DISTRIBUTE != nullptr && Quest::NewCamp_NCCHAPTER1_CARRYWATER_CARRYWATER_OBJ_DISTRIBUTE.IsRunning() && Horatio != nullptr"),
        ],
    },
    {
        "id": "scorpio-hello-castle-permission",
        "desc": "Scorpio greets the hero once Thorus has let him into the castle, not only after Gomez made him a Shadow",
        # Shifroval #954: the greeting needed JOINOC succeeded (Gomez), so its 'came to join' and swampweed answers could
        # never show. Every Thorus route into the castle sets Thorus_Permission_Exterior; a Shadow keeps the old way in.
        "edits": [
            (CONV + "Conversation_OC_GRD_SCORPIO_205.as",
             "                if (Quest::OldCamp_OCCHAPTER1_JOINOC != nullptr && !Quest::OldCamp_OCCHAPTER1_JOINOC.HasSucceeded())\n",
             "                if (G1R.Thorus_Permission_Exterior == 0 && Quest::OldCamp_OCCHAPTER1_JOINOC != nullptr && !Quest::OldCamp_OCCHAPTER1_JOINOC.HasSucceeded())\n"),
        ],
    },
    {
        "id": "scorpio-welcome-before-ch4",
        "desc": "Scorpio's welcome for new guards no longer plays in chapter 4 after the hero was thrown out of the Old Camp",
        # Shifroval #954: the welcome only checked the guard guild, which a banished hero keeps until he joins another camp
        "edits": [
            (CONV + "Conversation_OC_GRD_SCORPIO_205.as",
             "                return Hero != nullptr && Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_OldCamp_Guard);\n",
             "                return Hero != nullptr && Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_OldCamp_Guard) && G1R != nullptr && !G1R.HasReachedChapter(4);\n"),
        ],
    },
    {
        "id": "urshak-ulumulu-questions-once",
        "desc": "Ur-Shak's two extra Ulu-Mulu questions can each be asked once, like his other questions",
        # Shifroval #958: the only sub-topics in his file without HideIfKnows, and both return to the menu
        "edits": [
            (CONV + "Conversation_UL_OSL_UrShak_2200.as",
             "            default Caption = LocText(\"INFO_ORCSHAMAN_ULUMULU_15_%s\");\n"
             "            default PriorityRank = 0;\n"
             "            default bIsSubTopic = true;\n" % n,
             "            default Caption = LocText(\"INFO_ORCSHAMAN_ULUMULU_15_%s\");\n"
             "            default PriorityRank = 0;\n"
             "            default bIsSubTopic = true;\n"
             "            \n"
             "            default Rules.HideIfKnows(UChoiceOrcshamanUlumulu%s);\n" % (n, cls))
            for n, cls in (("12", "Fm"), ("08", "Vm"))
        ],
    },
    {
        "id": "silas-removed-after-turn-in",
        "desc": "Silas leaves the tavern once the hero turns him in to the Rice Lord, also after the join talk with Lares",
        # Steam #964: RemoveSilas only ran in Lares' join talk (guildless, chapter 1); a later turn-in left him for good.
        # RemoveSilas checks SilasRemoved itself, so Lares' call stays harmless.
        "edits": [
            (CONV + "Conversation_NC_BAU_RICELORD_900.as",
             "                G1R.SilasGuilty = 1;\n",
             "                G1R.SilasGuilty = 1;\n"
             "                G1R.RemoveSilas();\n", 2),
        ],
    },
    {
        "id": "castle-gate-open-until-massacre",
        "desc": "The castle gate no longer shuts at Corristo's last talk, so a hero who walks out before the Fire Mages die can get back in",
        # Steam #965/#966: Corristo put guard 222 on his gate-closing routine before the massacre; the massacre
        # cinematic gives him the same routine right after (StoryFunctions FireMagesCinematic), so it still shuts then
        "edits": [
            (CONV + "Conversation_OC_KDF_CORRISTO_402.as",
             "                if (ensure(IsValid(OC_GRD_GUARD07_222))) { OC_GRD_GUARD07_222.ExchangeDailyRoutineToClass(UDailyRoutine_OC_GRD_Guard07_222_FMTaken); }\n",
             ""),
        ],
    },
    {
        "id": "torlof-join-advice-guildless",
        "desc": "Torlof's advice to win Lares' people over and rob the Old Camp is only offered to a hero without a camp",
        # Steam #968: the topic also showed for a New Camp rogue, who has already done all that
        "edits": [
            (CONV + "Conversation_NC_SLD_TORLOF_737.as",
             "                if (Hero != nullptr && Hero.IsTrulyPartOfGuild(GameplayTag::Guild_None))\n"
             "                    return true;\n"
             "                \n"
             "                if (Hero != nullptr && Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_NewCamp_Rogue))\n"
             "                    return true;\n",
             "                if (Hero != nullptr && Hero.IsTrulyPartOfGuild(GameplayTag::Guild_None))\n"
             "                    return true;\n"),
        ],
    },
    {
        "id": "gorhanis-level-only",
        "desc": "Gor Hanis accepts the arena challenge from level 15 on, as the developers describe it; he no longer also waits for Diego to send the hero to Thorus",
        "edits": [(
            CONV + "Conversation_SC_TPL_GORHANIS_1422.as",
            "if (Hero.GetLevelAttribute() >= 15 && Quest::OldCamp_OCCHAPTER1_JOINOC_JOINOC_OBJ_THORUS != nullptr"
            " && Quest::OldCamp_OCCHAPTER1_JOINOC_JOINOC_OBJ_THORUS.HasBeenStarted())\n",
            "if (Hero.GetLevelAttribute() >= 15)\n", 2)],
    },
    {
        "id": "jackal-freemine-blocked-path",
        "desc": "Jackal starts his Free Mine conversation when the hero approaches on foot",
        # Nexus 182191137. The stationary guard could warn about a blocked path before
        # the hero reached the dialogue trigger. Leave his other routines unchanged.
        "edits": [(
            r"AI\AIAgent\Human\Config\OC_GRD_Jackal_201\DailyRoutine_OC_GRD_Jackal_201.as",
            "class UDailyRoutine_OC_GRD_Jackal_201_Fmtaken : UDailyRoutine_OC_GRD_Jackal_201_Ownership\n{\n",
            "class UDailyRoutine_OC_GRD_Jackal_201_Fmtaken : UDailyRoutine_OC_GRD_Jackal_201_Ownership\n{\n"
            "    default OverrideAllowBlockingPathWhileStationary = false;\n")],
    },
    {
        "id": "gorn-freemine-jackal",
        "desc": "Gorn talks to the hero at the Free Mine also when he joined through Jackal's talk instead of his own",
        # FreeMineJackal sends Gorn along without the flag his own Myway/Rejoin talks set, and every Gorn talk at
        # the mine needs it: he waited at the entrance for good (Steam crash thread #905; seen in the test driver)
        "edits": [(
            "Story\\Support\\G1R\\StoryFunctions.as",
            "        FCharacterUniqueName(n\"NC_SLD_Gorn_699\").NPCState.JoinPartyOf(FCharacterUniqueName(n\"Hero\").CharacterState);\n",
            "        FCharacterUniqueName(n\"NC_SLD_Gorn_699\").NPCState.JoinPartyOf(FCharacterUniqueName(n\"Hero\").CharacterState);\n"
            "        G1R::UStoryG1R::Get().Gorn_JoinedForFM = 1;\n",
        )],
    },
    {
        "id": "lester-meeting-range",
        "desc": "The Old Mine meeting of the four friends starts with the hero up to 7.5 m from Lester instead of 4 m",
        # the forced talk used the default 400 range; with the hero 5 m away it never started (test driver)
        "edits": [(
            CONV + "Conversation_SC_NOV_LESTER.as",
            "            default DebugId = int64(0xf5b9b345b80925bd);\n"
            "            default Caption = FText::FromString(\"[Forced Conversation]\");;\n"
            "            default PriorityRank = -1;\n"
            "            default ForceSettings.ApproachBy = EConversationForceWalk::None;\n",
            "            default DebugId = int64(0xf5b9b345b80925bd);\n"
            "            default Caption = FText::FromString(\"[Forced Conversation]\");;\n"
            "            default PriorityRank = -1;\n"
            "            default ForceSettings.ApproachBy = EConversationForceWalk::None;\n"
            "            default ForceSettings.RangeType = EConversationForceRangeType::FarRange;\n",
        )],
    },
    {
        "id": "velaya-after-gomez",
        "desc": "Velaya no longer asks when they are leaving once Gomez is dead (matches Seraphia's matching talk)",
        # UChoiceSeraphia137011 checks Gomez dead; UChoiceVelaya136965 missed it, so a hero who skipped
        # talking to Velaya in chapter 3 could get "When are we leaving?" after killing the castle barons
        "edits": [(
            CONV + "Conversation_OC_WOC_VELAYA_108.as",
            "                if (Quest::OldCamp_OCCHAPTER4_ESCAPEPLAN != nullptr && Quest::OldCamp_OCCHAPTER4_ESCAPEPLAN.HasBeenStarted())\n"
            "                    return false;\n"
            "                \n"
            "                if (Hero != nullptr && !Hero.IsInConversation())\n"
            "                    return false;\n"
            "                \n"
            "                return true;\n",
            "                if (Quest::OldCamp_OCCHAPTER4_ESCAPEPLAN != nullptr && Quest::OldCamp_OCCHAPTER4_ESCAPEPLAN.HasBeenStarted())\n"
            "                    return false;\n"
            "                \n"
            "                if (Hero != nullptr && !Hero.IsInConversation())\n"
            "                    return false;\n"
            "                \n"
            "                if (Gomez != nullptr && Gomez.IsEveryoneOfThisKindDead())\n"
            "                    return false;\n"
            "                \n"
            "                return true;\n",
        )],
    },
    {
        "id": "lee-after-beer",
        "desc": "Saturas' talk after the massacre no longer sends Lee back to the dam once his beer talk has happened",
        # UChoiceSaturas97988 set Lee to Damnpast unconditionally, while UChoiceLee149223 (the only talk there
        # that sends him back to Start) hides once started, stranding Lee on the dam (report by Zefir015)
        "edits": [(
            CONV + "Conversation_NC_KDW_SATURAS_600.as",
            "                if (ensure(IsValid(Lee))) { Lee.ExchangeDailyRoutineToClass(UDailyRoutine_NC_SLD_Lee_700_Damnpast); }\n",
            "                if (ensure(IsValid(Lee)) && (Hero == nullptr || !Hero.HasKnowledgeOf(UChoiceLee149223))) { Lee.ExchangeDailyRoutineToClass(UDailyRoutine_NC_SLD_Lee_700_Damnpast); }\n",
        )],
    },
    {
        "id": "combat-tokens-realtime",
        "desc": "Attack tokens start at the group's full pool and recover on world delta time instead of freezing after 5 attacks when game time is paused",
        # UAIGroup_TokenSystem ignored InInitialTokenPoolAmount (staying at 3 instead of 4) and measured recovery
        # through FInGameTime, which stops under UGameTimeSubsystem::FreezeTime (1v1 stuck at 0 after 5 attacks,
        # group fights stuck at 0, partial recovery stuck after 1 step)
        "edits": [
            (
                "AI\\States\\FightAI\\CombatState\\AIGroup_Combat.as",
                "        AttackTokenSystem.TickTimers();\n",
                "        AttackTokenSystem.TickTimers(DeltaSeconds);\n",
            ),
            (
                "AI\\States\\FightAI\\CombatState\\AIGroup_Combat.as",
                "        _TokenRecoveryFrequencySeconds = InTokenRecoveryFrequencySeconds;\n    }\n",
                "        _TokenRecoveryFrequencySeconds = InTokenRecoveryFrequencySeconds;\n        _TokenPool = InInitialTokenPoolAmount;\n    }\n",
            ),
            (
                "AI\\States\\FightAI\\CombatState\\AIGroup_Combat.as",
                "        _LastTimeTokenPoolWentUnderMaximum = FInGameTime::Now();\n        return true;\n",
                "        _RecoveryElapsed = 0.0f;\n        return true;\n",
            ),
            (
                "AI\\States\\FightAI\\CombatState\\AIGroup_Combat.as",
                "    void TickTimers()\n"
                "    {\n"
                "        // Nothing to do if token pool has never been under maximum\n"
                "        if (!_LastTimeTokenPoolWentUnderMaximum.IsValid())\n"
                "            return;\n"
                "\n"
                "        // Not enough time has passed since TokenPool under maximum\n"
                "        float TimePassedSinceTokenPoolUnderMaximum = _LastTimeTokenPoolWentUnderMaximum.AgeInRealtimeSeconds;\n"
                "        if (TimePassedSinceTokenPoolUnderMaximum < TokenRecoveryFrequencySeconds)\n"
                "            return;\n"
                "\n"
                "        // Already recovered after last time under maximum\n"
                "        if (_LastTimeTokenRecoveryTriggered.IsValid() && \n"
                "            _LastTimeTokenRecoveryTriggered.AgeInRealtimeSeconds + TokenRecoveryFrequencySeconds <= _LastTimeTokenPoolWentUnderMaximum.AgeInRealtimeSeconds)\n"
                "            return;\n"
                "\n"
                "        if (!_LastTimeTokenRecoveryTriggered.IsValid())\n"
                "        {\n"
                "            RecoverTokenPool();\n"
                "            return;\n"
                "        }\n"
                "\n"
                "        // Not enough time has passed since last recovery\n"
                "        float TimePassedSinceLastRecovery = _LastTimeTokenRecoveryTriggered.AgeInRealtimeSeconds;\n"
                "        if (TimePassedSinceLastRecovery < TokenRecoveryFrequencySeconds)\n"
                "            return;\n"
                "\n"
                "        RecoverTokenPool();\n"
                "    }\n"
                "\n"
                "    private void RecoverTokenPool()\n"
                "    {\n"
                "        _TokenPool = Math::Clamp(_TokenPool + TokenRecoverAmount, 0, TokenMaximumOnRecover);\n"
                "        _LastTimeTokenRecoveryTriggered = FInGameTime::Now();\n"
                "    }\n",
                "    private float _RecoveryElapsed = 0.0f;\n"
                "\n"
                "    void TickTimers(float DeltaSeconds = 0.0f)\n"
                "    {\n"
                "        if (_TokenPool >= TokenMaximumOnRecover)\n"
                "            return;\n"
                "\n"
                "        _RecoveryElapsed += DeltaSeconds;\n"
                "        if (_RecoveryElapsed < TokenRecoveryFrequencySeconds)\n"
                "            return;\n"
                "\n"
                "        RecoverTokenPool();\n"
                "    }\n"
                "\n"
                "    private void RecoverTokenPool()\n"
                "    {\n"
                "        _TokenPool = Math::Clamp(_TokenPool + TokenRecoverAmount, 0, TokenMaximumOnRecover);\n"
                "        _RecoveryElapsed = 0.0f;\n"
                "    }\n",
            ),
        ],
    },
    {
        "id": "yberion-focus",
        "desc": "Y'Berion's focus is handed to Y'Berion with GiveItemTo like the other foci (the last GiveItemToLook in the game)",
        "edits": [(
            CONV + "Conversation_SC_GUR_YBERION_1200.as",
            "                Hero.AI.GiveItemToLook(YBerion, UItMs_Focus_01, 1);\n"
            "                DC(int64(0x40993ccb42646e64), EConversationDebugInfo::Done);\n"
            "                DC(int64(0x1b60bfc8f3121a23), EConversationDebugInfo::Executing);\n"
            "                Hero.RemoveItemFromInventory(UItMs_Focus_01, 1, 0);\n",
            "                Hero.AI.GiveItemTo(YBerion, UItMs_Focus_01, 1);\n"
            "                DC(int64(0x40993ccb42646e64), EConversationDebugInfo::Done);\n"
            "                DC(int64(0x1b60bfc8f3121a23), EConversationDebugInfo::Executing);\n"
            "                YBerion.RemoveItemFromInventory(UItMs_Focus_01, 1, 0);\n",
        )],
    },
    {
        "id": "inextremo-prop-empty-tags",
        "desc": "InExtremoPropComponent skips saving its per-actor key when the owner has no Tags instead of indexing Tags[0]",
        # IsPerformaceCompleted already checks Tags.IsEmpty(), while OnPerformaceCompleted and ResetAll indexed Tags[0]
        # unconditionally, throwing an out-of-bounds script error that aborted AStageManager::OnSequenceFinished_Scriptable
        "edits": [
            (
                "Gameplay\\Magic\\Components\\InExtremo\\InExtremoPropComponent.as",
                "        auto saveKey = m_SaveKeyPrefix.ToString().Append(GetOwner().Tags[0].ToString());\n"
                "        if(GetOwner().GetLocalRole() == ENetRole::ROLE_Authority)\n"
                "        {\n"
                "            AG1RGameState::SaveWorldFloatData(GetWorld(), FName(saveKey), 1);\n",
                "        if(GetOwner().GetLocalRole() == ENetRole::ROLE_Authority)\n"
                "        {\n"
                "            if(!GetOwner().Tags.IsEmpty())\n"
                "            {\n"
                "                auto saveKey = m_SaveKeyPrefix.ToString().Append(GetOwner().Tags[0].ToString());\n"
                "                AG1RGameState::SaveWorldFloatData(GetWorld(), FName(saveKey), 1);\n"
                "            }\n",
            ),
            (
                "Gameplay\\Magic\\Components\\InExtremo\\InExtremoPropComponent.as",
                "        auto saveKey = m_SaveKeyPrefix.ToString().Append(GetOwner().Tags[0].ToString());\n"
                "        if(GetOwner().GetLocalRole() == ENetRole::ROLE_Authority)\n"
                "        {\n"
                "            AG1RGameState::SaveWorldFloatData(GetWorld(), FName(saveKey), 0);\n"
                "        }\n",
                "        if(!GetOwner().Tags.IsEmpty() && GetOwner().GetLocalRole() == ENetRole::ROLE_Authority)\n"
                "        {\n"
                "            auto saveKey = m_SaveKeyPrefix.ToString().Append(GetOwner().Tags[0].ToString());\n"
                "            AG1RGameState::SaveWorldFloatData(GetWorld(), FName(saveKey), 0);\n"
                "        }\n",
            ),
        ],
    },
    {
        "id": "trader-goods-doubled",
        "desc": "Goods a trader gets in a later chapter are no longer added a second time when a save is loaded",
        # Native: the load adds the full amount of every good that has no saved restock target yet, and a chapter
        # change only puts the goods into the stock. A target of 0 from the start keeps the load from adding them.
        "edits": [(
            "Items\\GenericItems\\TraderConfigBase.as",
            "    void AddTraderItemAllDifficulties(TSubclassOf<UItemDefinition> item, int count, FString event)\n    {\n",
            "    void AddTraderItemAllDifficulties(TSubclassOf<UItemDefinition> item, int count, FString event)\n    {\n"
            "        // loading a save adds goods without a restock target a second time: every item gets a target from the start\n"
            "        if (event != \"OnWorldStart\")\n"
            "            AddTraderItemAllDifficulties(item, 0, \"OnWorldStart\");\n",
        )],
    },
]

# Optional tweaks mod (Kandro78-G1RUnofficialPatchTweaks): exploit and design changes that stay out of the patch.
# Its files must not overlap with FIXES files (two mods patching one file is untested); make-patches.py checks.
TWEAKS = [
    {
        "id": "kalom-mandibles-gone",
        "desc": "Cor Kalom uses up the minecrawler mandibles he is given: knocking him out no longer returns them (Shifroval 98)",
        "edits": [
            (CONV + "Conversation_SC_GUR_CORKALOM_1201.as",
             "                    Hero.AI.GiveItemTo(CorKalom, UItAt_Crawler_01, %d);\n" % n,
             "                    Hero.RemoveItemFromInventory(UItAt_Crawler_01, %d, 0);\n" % n)
            for n in (10, 3)
        ] + [(
            # with one or two mandibles he paid a potion and took nothing, as often as the line was chosen
            CONV + "Conversation_SC_GUR_CORKALOM_1201.as",
            "                    Other.Remember(n\"choice_gur_1201_corkalom_crawlerzangen_exit_3\");\n",
            "                    Hero.RemoveItemFromInventory(UItAt_Crawler_01, Hero.HasItem(UItAt_Crawler_01, 2, 0) ? 2 : 1, 0);\n"
            "                    Other.Remember(n\"choice_gur_1201_corkalom_crawlerzangen_exit_3\");\n",
        )],
    },
    {
        "id": "dusty-gate-guard-range",
        "desc": "The gate guard notices Dusty in the hero's party from further away (Shifroval 97)",
        # unverified in-game: FarRange is assumed to be wider than the default the topic had
        "edits": [(
            CONV + "Conversation_OCR_GRD_GATEGUARD03_214.as",
            "            default DebugId = int64(0xbb964de693693d17);\n"
            "            default Caption = FText::FromString(\"[Forced Conversation]\");;\n"
            "            default PriorityRank = -1;\n",
            "            default DebugId = int64(0xbb964de693693d17);\n"
            "            default Caption = FText::FromString(\"[Forced Conversation]\");;\n"
            "            default PriorityRank = -1;\n"
            "            default ForceSettings.RangeType = EConversationForceRangeType::FarRange;\n",
        )],
    },
    {
        "id": "gornabar-no-amulet",
        "desc": "Gor Na Bar no longer carries a Brotherhood amulet that gets the hero past Thorus (Shifroval 17)",
        # new games; UUPTweaksWorld takes it from him in running saves
        "edits": [(
            "AI\\AIAgent\\Human\\Config\\OM_TPL_GorNaBar_1400\\CharacterDefinition_OM_TPL_GorNaBar_1400.as",
            "    default AddToInventory(UItAt_Amulet_Brotherhood::StaticClass(), 1, EInventoryTypes::MainContainer); \n",
            "",
        )],
    },
    {
        "id": "uriziel-strange-sword-no-innos",
        "desc": "The uncharged Uriziel (\"Strange Sword\") no longer says \"The sword of Innos\" before Xardas has named it (Shifroval 154)",
        # texts checked in Story/Cache/AlkimiaLocalization_00000000.lcache: name "Strange Sword", description
        # "The sword of Innos."; most two-handed weapons have no description, so the line is just dropped
        "edits": [(
            "Items\\GenericItems\\WeaponsTwoHandedGeneric.as",
            "    default m_Description = \"ItMw_2H_Sword_Uriziel_01_description\";\n",
            "",
        )],
    },
    {
        "id": "mordrag-escort-after-lares",
        "desc": "Mordrag still offers to lead the hero to the New Camp after Lares has started the joining quest (Shifroval 69)",
        "edits": [
            (CONV + "Conversation_OC_ORG_MORDRAG_826.as",
             "                if (Quest::NewCamp_NCCHAPTER1_JOINNC != nullptr && Quest::NewCamp_NCCHAPTER1_JOINNC.HasBeenStarted())\n"
             "                    return false;\n", ""),
            (CONV + "Conversation_OC_ORG_MORDRAG_826.as",
             "                return Quest::NewCamp_NCCHAPTER1_JOINNC != nullptr && !Quest::NewCamp_NCCHAPTER1_JOINNC.HasBeenStarted();\n",
             "                return Hero != nullptr && Hero.IsTrulyPartOfGuild(GameplayTag::Guild_None);\n"),
            # the escort starts the quest only when Lares has not
            (CONV + "Conversation_OC_ORG_MORDRAG_826.as",
             "                if (Hero != nullptr && Hero.IsTrulyPartOfGuild(GameplayTag::Guild_None))\n"
             "                {\n                    DC(int64(0x6529242ba425b952), EConversationDebugInfo::Executing);\n",
             "                if (Hero != nullptr && Hero.IsTrulyPartOfGuild(GameplayTag::Guild_None) && !Quest::NewCamp_NCCHAPTER1_JOINNC.HasBeenStarted())\n"
             "                {\n                    DC(int64(0x6529242ba425b952), EConversationDebugInfo::Executing);\n"),
        ],
    },
]

# Rogues take any of the three joints: a design change (the game only takes the cheapest one), so a tweak
TWEAKS += [
    {
        "id": "rogues-buy-any-joint",
        "desc": "Rogues and mercenaries buy any of the three swampweed kinds for Baal Kagan's errand, not only the cheapest",
        "edits": _joint_edits("NC_ORG", 3) + _joint_edits("NC_SLD", 2),
    },
]

# Steam 564785190210163936: 21 NPCs stand up 5 s after a knockout instead of 35 s. Kirgo, Kharim, Gor Hanis,
# Gor Na Dun, Jan, Rayk, Harlok and Nyras keep 5 s: their win talks need HasRecentlyDefeated (60 real seconds).
# UGE_Human is exactly UGE_Human_ReducedDefeatedTime minus its swap to UGA_Defeated_NPC_Reduced (GEs_Human.as)
TWEAKS.append({
    "id": "longer-knockouts",
    "desc": "Grim, Bullit, Orry, Mud, Mordrag, Malon, Lefty, Shrike, Jacko, Renyu, the blackmailer and two rogues stay down 35 s after a knockout like everyone else, not 5 s",
    "edits": [(
        "AI\\AIAgent\\Human\\Config\\%s\\CharacterDefinition_%s.as" % (npc, npc),
        "    default m_AbilitiesEffect = UGE_Human_ReducedDefeatedTime::StaticClass();\n",
        "    default m_AbilitiesEffect = UGE_Human::StaticClass();\n",
    ) for npc in ("OC_VLK_Grim_580", "OCR_GRD_Bullit_203", "OC_GRD_Orry_254", "OC_VLK_Mud_574", "OC_ORG_Mordrag_826",
                  "NC_BAU_Malon_930", "NC_ORG_Lefty_844", "NC_ORG_Shrike_842", "UL_ORG_Jacko_862", "UL_ORG_Renyu_860",
                  "UL_ORG_Blackmailer_888", "UL_ORG_Rogue01_1501", "UL_ORG_Rogue03_1503")],
})

# --- 1.0.40: friends who watch the hero transform remember it ---
FIXES += [
    {
        "id": "transformation-witnessed",
        "desc": "Friends who watch the hero turn into a creature no longer attack him for it",
        # The game's rule spares friends who saw the transformation in the last 10 minutes, but nothing ever
        # stored that they saw it: UAIEventResponse_MemorizeWitnessedTransformation was used nowhere
        # (Shifroval's list 37).
        "edits": [
            ("AI\\AssessmentResponseSystem\\AssessmentResponseModules\\Submodules\\AIARM_SpellEffects.as",
             "        .Then(UAIEventResponse_VoiceReaction(GameplayTag::Sound_Voice_Reaction_General_Surprise_Magic_Friendly, EPerceptionCharacterType::SensedCharacter));",
             "        .Then(UAIEventResponse_MemorizeWitnessedTransformation())\n"
             "        .Then(UAIEventResponse_VoiceReaction(GameplayTag::Sound_Voice_Reaction_General_Surprise_Magic_Friendly, EPerceptionCharacterType::SensedCharacter));"),
        ],
    },
]

# --- 1.0.40: Baal Tyon's listeners stop listening to an empty spot (tracker 119) ---
# Cor Angar's talk puts novices 16, 24 and 43 on an all-day Listen at Tyon's preaching spot; the camp split
# moves Tyon to Cor Kalom's camp and nothing gives them their day back (save repair: RestoreTyonListeners)
FIXES += [
    {
        "id": "tyon-listeners-after-split",
        "desc": "When Baal Tyon leaves with Cor Kalom, his three listeners go back to their normal day",
        "edits": [(
            SF,
            "        FCharacterUniqueName(n\"SC_GUR_BaalTyon_1210\").NPCState.SetTrueGuild(UGE_Guild_Human_SwampCamp_Kalomnist_Guru);\n    }\n",
            "        FCharacterUniqueName(n\"SC_GUR_BaalTyon_1210\").NPCState.SetTrueGuild(UGE_Guild_Human_SwampCamp_Kalomnist_Guru);\n    }\n"
            + "".join(
                "    if(IsValid(FCharacterUniqueName(n\"SC_NOV_%s\").NPCState) && FCharacterUniqueName(n\"SC_NOV_%s\").NPCState.HasAssignedDailyRoutine(UDailyRoutine_SC_NOV_%s_AfterTalkingToAngar))\n"
                "        FCharacterUniqueName(n\"SC_NOV_%s\").NPCState.ExchangeDailyRoutineToClass(UDailyRoutine_SC_NOV_%s_Start::StaticClass());\n" % ((n,) * 5)
                for n in ("Novice16_1323", "Novice24_1335", "Novice43_1355")),
        )],
    },
]

# Text corrections: {text key as the game's scripts write it: (comment, {language: corrected text})}.
# make-patches.py writes them to the patch's Story/Conversation/text/fixes.textdb.yaml together with the game's
# current text of every other language of that key: a key listed in a mod's file replaces the game's whole
# entry, so a file with only the corrected languages made the others fall back to English (seen 2026-11-11:
# a German game showed the English line). English goes under english_newer, German under german_new.
# Translations other than English are AI-written, with the names as the game's other lines write them.
TEXT_FIXES = {
    "CH1_JOINPSI_ENTRY_5": (
        "Swamp Camp joining quest: this journal entry said \"him\" where the others name the guru (Shifroval, text list 12)", {
            "english_newer": "Convinced Baal Cadar. (He also praised my skill.)",
            "russian": "Мне удалось убедить Идола Кадара. (Он меня даже похвалил.)",
            "polish": "Przekonałem Baala Cadara. (Pochwalił moje umiejętności).",
            "french": "J’ai convaincu Baal Cadar, et il a également loué mes compétences.",
            "spanish": "Convencí a Baal Cadar. (También alabó mi habilidad).",
            "italian": "Ho convinto Baal Cadar. (Ha anche lodato la mia abilità.)",
            "brazilian": "Convenci o Baal Cadar. (Ele também elogiou as minhas habilidades.)",
            "schinese": "我说服了巴尔·卡达尔。（他也称赞了我的技巧。）",
            "japanese": "バール・サーダールを説得できた。（スキルを褒められた。）",
        }),
    "CH1_JOINPSI_ENTRY_6": (
        "the same for Baal Orun's approval", {
            "english_newer": "Baal Orun was impressed. Said they'd need men like me.",
            "russian": "Я понравился Идолу Орану. Он сказал, что Братству нужны такие люди.",
            "polish": "Baal Orun był pod wrażeniem. Powiedział, że potrzebują takich, jak ja.",
            "french": "Baal Orun a été impressionné. Il m’a dit qu’ils avaient besoin d’hommes comme moi.",
            "spanish": "Baal Orun se mostró impresionado. Dijo que necesitaban hombres como yo.",
            "italian": "Baal Orun era molto colpito. Ha detto che c'è un gran bisogno di uomini come me.",
            "brazilian": "O Baal Orun ficou impressionado. Disse que precisam de homens como eu.",
            "schinese": "巴尔·奥伦对我印象深刻。说兄弟会正需要我这样的人。",
            "japanese": "バール・オランに認めてもらえた。私のような仲間を探していたようだ。",
        }),
    "TEXT_WIP_RDMVSBC_20240910_145829": (
        "Ur-Shak about Xardas: the Russian subtitle said \"necromancer\" where the voice and the other languages "
        "say \"demon summoner\" (Shifroval, text list 19)", {
            "russian": "Ксардас… призыватель демонов. Он мне не нравится. Но ты меня выручил, и я готов слушать.",
        }),
    "DIA_MILTEN_COMESBACK_02_00": (
        "Milten after the hero kept the Fire Mages' letter: the German subtitle blamed a broken seal where every "
        "other language says a lack of trust (Steam 581680955258992050; the German voice was not checked)", {
            "german_new": "In Ordnung. Meister Corristo war zwar enttäuscht, weil du uns so wenig Vertrauen entgegenbringst ...",
        }),
    "DIA_MILTEN_COMESBACK_02_01": (
        "Milten's next line on the same branch thanked the hero for delivering the letter although the hero still "
        "holds it until Torrez hands over the reward (Asgahn, Workshop 3833295241; voice lines stay vanilla)", {
            "english_new": "However, he said you can go see Torrez about your reward. ",
            "german_new": "Jedoch sagt er, du sollst dir von Torrez deine Belohnung abholen. ",
            "french": "...Toutefois, il te fait savoir que tu peux aller parler à Torrez pour obtenir ta récompense. ",
            "italian": "Comunque, dice di rivolgerti a Torrez per la tua ricompensa. ",
            "spanish": "No obstante, dice que puedes ver a Torrez para recibir tu recompensa. ",
            "brazilian": "Mas ele disse que você pode ir falar com o Torrez sobre a sua recompensa. ",
            "polish": "Poleca ci jednak udać się do Torreza po odbiór nagrody. ",
            "russian": "Однако он велел передать: найди Торреза, он выдаст тебе награду. ",
            "schinese": "不过，他说你可以去见托雷兹、领取你的奖赏。 ",
            "japanese": "それでも、トレズに報酬をもらいに行けと言っていた。 ",
        }),
}
