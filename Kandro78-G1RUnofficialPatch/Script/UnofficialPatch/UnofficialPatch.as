// G1R Unofficial Patch: the script code behind the fixes. The dialogue fixes themselves are the
// ScriptPatches; this file holds a helper they call and the repairs for saves the bugs already hit.
// The game's save migrations have no version filter and run on every load, so every repair here
// checks the broken state first and does nothing on a healthy save.

// LearnSkill with its own ore price: the game always charges the skill's OreCost, which for some
// teachers differs from the price their dialogue names (Cord: says 30, the skill costs 50)
UFUNCTION(BlueprintCallable)
mixin bool UP_LearnSkillForOre(AGothicCharacterState CharacterState, TSubclassOf<UGE_Skill_Generic> SkillClass, int Ore) allow_discard
{
    if (CharacterState.Inventory.GetOreCount() < Ore || !CharacterState.HasEnoughSkillpointsToLearnSkill(SkillClass))
        return false;
    if (!CharacterState.LearnSkill(SkillClass, bApplyCosts = false))
        return false;

    // the costs as LearnSkill pays them, with the ore price swapped
    UGE_Skill_Generic Skill = Cast<UGE_Skill_Generic>(SkillClass.Get().GetDefaultObject());
    FGameplayEffectContextHandle Context = CharacterState.AbilitySystemComponent.MakeEffectContext();
    FGameplayEffectSpecHandle PaySp = CharacterState.AbilitySystemComponent.MakeOutgoingSpec(UGE_SkillPay_SP::StaticClass(), 1.0f, Context);
    PaySp.GetSpec().SetByCallerMagnitude(GameplayTag::GE_Param_Skillpoints, -Skill.GetSPCost());
    CharacterState.AbilitySystemComponent.ApplyGameplayEffectSpecToSelf(PaySp);
    CharacterState.Inventory.RemoveOre(Ore);
    return true;
}

#ifdef WITH_STORY_G1R

// Optional Tweaks (cesarztemeri, Nexus 700, 2026-12-05): when the tweaks mod is loaded and the hero
// reassured Seraphia about the Swamp Camp in chapter 3 (UTopic_Seraphia_136773), Saturas' Fire Mage
// talk leaves Syra alive so the women can be saved in chapter 5 instead.
bool UP_SyraSparedByChoice(const AGothicCharacterState Hero)
{
    return UClass::FindClassFromName(n"UPTweaks_SyraChoice") != nullptr
        && Hero != nullptr
        && Hero.HasSaid(LocText("TEXT_WIP_WKHQRQD_20250110_113440_686"));
}

// the book page entry blueprint's own function "Set Image" (W_AnimatedBook_Page_Content)
delegate void FUPSetBookImage(UTexture2D Image, FLinearColor Tint);

// UEnhancedInputLocalPlayerSubsystem.GetUserSettings, which the script API leaves out
delegate UEnhancedInputUserSettings FUPGetInputSettings();

// repairs that need the loaded world (party members, doors, the hero's skills)
class UUPWorldRepairs : UGothicModExt_WorldSubsystem
{
    UFUNCTION(BlueprintOverride)
    void HandleReadyForPlay()
    {
        ReleaseDiggers();
        OpenDemonLordDoor();
        RestoreRazorPlates();
        ReturnLeeToBridge();
        SendLeeHomeFromDam();
        RestartBanditsCamp();
        RestoreStoneSketch();
        SendRogue04Home();
        MakeGomezMortal();
        RemoveStoneFromParty();
        RestoreYardGuards();
        RestoreTyonListeners();
        StopMudEscortTalk();
        RestoreStoneSharpening();
        ReturnMelvinToSermons();
        RelieveGhorimAgain();
        MakeArenaFightersLootable();
        RestoreTempleTemplarGuild();
        RemoveTurnedInSilas();
        LetGornTalkAtFreeMine();
        // card entries (creatures, places) whose unlock quest succeeded without starting them: start them now,
        // so they unlock as soon as their own condition holds (list generated from the game's quest files)
        UPCardEntries::StartLeftOut();
        System::SetTimer(this, n"ReturnThorusToGate", 10.0, true);
        System::SetTimer(this, n"BringGurusToInvocation", 10.0, true);
        System::SetTimer(this, n"FinishLevelUps", 1.0, true);
        System::SetTimer(this, n"RecoverUluTalisman", 10.0, true);
        System::SetTimer(this, n"EndFallenSkeletons", 3.0, true);
        System::SetTimer(this, n"RepairBookPages", 0.5, true);
        System::SetTimer(this, n"RestoreJumpKey", 5.0, false);
        bStoneTunnelOpen = false;
        NudgedLevel = -1;
        System::SetTimer(this, n"OpenStoneTunnel", 2.0, true);
    }

    // The undead orc in the Abandoned Mine temple is the only source of the Ulu talisman ("Missing Apprentice",
    // Cor Kalom, the barrier). Zicrys's save (Steam, Shifroval's thread #928): killed by a bow headshot, his body
    // fell about 50 m below his spawn (Z 857 -> -4186) with the talisman still on him. A dead orc far below his
    // post is put back on his spawn point, where the hero can loot him as usual (Shifroval #937).
    UFUNCTION()
    void RecoverUluTalisman()
    {
        AGothicCharacterState hero = FCharacterUniqueName(n"Hero").CharacterState;
        if (hero == nullptr || hero.Inventory.CountItemsOfClass(UItAt_Amulet_Ulu_Talisman) > 0)
            return;
        for (AGothicCharacterState orc : AGothicCharacterState::FindAllByUniqueName(n"AM_UOW_UndeadOrcTempleGuard01_3032"))
        {
            // spawn point WP_AM_UNDEADORC_SPAWN_01 is at Z 857 (save data); 20 m below is well under the temple floor
            if (orc == nullptr || !orc.IsDead() || orc.GetActorLocation().Z > 857.0 - 2000.0)
                continue;
            if (orc.Inventory.CountItemsOfClass(UItAt_Amulet_Ulu_Talisman) == 0)
                continue;
            // WP_AM_UNDEADORC_SPAWN_01 is a world point, not an interaction spot, so TeleportToSpot ignores it;
            // his standing place from Zicrys's G1R-033, set on the floor as TeleportToSpot does
            FVector spawn = FVector(92648.0, -75305.0, 857.0);
            FHitResult hit;
            if (MagicScript::FindFloorAtLocation(spawn, hit, orc.GetCharacter(), ECollisionChannel::IKTrace, -200, 10))
                spawn.Z = hit.ImpactPoint.Z + 50.0;
            orc.Teleport(spawn, FRotator(0, 0, 0));
        }
    }

    // Sleeper Temple: skeletons Varrag Unhilqt summons can drop through the arena floor (Z about 640) into the hall
    // 10 m below (Z about -480) and stay in the fight there, unseen. The game refuses to save during a fight, so
    // saving stayed blocked after his death (cesarztemeri, Nexus 700 comment 182493717). Once he is dead, the
    // fallen ones die too; those in the arena are left for the hero.
    UFUNCTION()
    void EndFallenSkeletons()
    {
        AGothicCharacterState priest = FCharacterUniqueName(n"ST_UOS_VarragUnhilqt").CharacterState;
        if (priest == nullptr || !priest.IsDead())
            return;
        for (AGothicCharacterState skeleton : AGothicCharacterState::FindAllByUniqueName(n"SkeletonWarrior"))
        {
            AGothicCharacter body = skeleton == nullptr ? nullptr : skeleton.GetCharacter();
            // a summoned one carries its summoner's name in its own
            if (body == nullptr || body.IsDead() || body.GetActorLocation().Z > 200.0 || !body.GetName().ToString().Contains("ST_UOS_VarragUnhilqt"))
                continue;
            UAbilitySystemComponent abilities = body.GetAbilitySystemComponent();
            if (abilities != nullptr)
                abilities.ApplyGameplayEffectToSelf(UGameplayEffect_DebugKillCharacter::StaticClass(), 0, abilities.MakeEffectContext());
        }
    }

    // Binding Space to Dodge's empty second slot and then "Reset" leaves Jump and the hidden FlyStart without a
    // key for good (game 1.1, Steam thread 562547345756011701); the game's own reset does not bring them back.
    UFUNCTION()
    void RestoreJumpKey()
    {
        ULocalPlayerSubsystem input = Subsystem::GetLocalPlayerSubsystemFromPlayerController(Gameplay::GetPlayerController(0), UEnhancedInputLocalPlayerSubsystem::StaticClass());
        if (input == nullptr)
            return;
        FUPGetInputSettings get;
        get.BindUFunction(input, n"GetUserSettings");
        UEnhancedInputUserSettings settings = get.IsBound() ? get.Execute() : nullptr;
        if (settings == nullptr)
            return;
        bool jump = ResetUnboundKey(settings, "IMC_Traversal_KBM", n"Jump");
        bool fly = ResetUnboundKey(settings, "IMC_StartFly_KBM", n"FlyStart");
        if (jump || fly)
        {
            settings.ApplySettings();
            settings.SaveSettings();
        }
    }

    bool ResetUnboundKey(UEnhancedInputUserSettings Settings, FString Context, FName Row)
    {
        UInputMappingContext imc = FAssetPreload::BlockingLoad(TSoftObjectPtr<UInputMappingContext>(FName("/Game/Inputs/Mappings/" + Context + "." + Context)));
        // the settings only know the rows of a registered context, and in a loaded game that is just the quick save keys
        if (imc == nullptr || (!Settings.IsMappingContextRegistered(imc) && !Settings.RegisterInputMappingContext(imc)))
            return false;
        UEnhancedPlayerMappableKeyProfile profile = Settings.GetCurrentKeyProfile();
        if (profile == nullptr || !profile.GetPlayerMappingRows().Contains(Row))
            return false;
        TArray<FKey> keys;
        profile.GetMappedKeysInRow(Row, keys);
        for (FKey key : keys)
        {
            if (!key.KeyName.IsNone())
                return false; // any key at all is the player's choice
        }
        FMapPlayerKeyArgs args;
        args.MappingName = Row;
        args.Slot = EPlayerMappableKeySlot::First;
        FGameplayTagContainer refused;
        Settings.UnMapPlayerKey(args, refused); // back to the context's own key
        return refused.IsEmpty();
    }

    // The game raises the level by one per experience gain (exe 1.1), so a reward worth two levels leaves
    // the hero a level and its 10 learning points behind until he earns experience again. An empty gain
    // makes the game check once more. Each state gets one: the game stops at level 36
    // (AttributeSet_LevelProgression.MaxLevel), and a hero there would otherwise get one every second.
    int NudgedLevel = -1;
    int NudgedXp = -1;
    int EmptyGains = 0;

    UFUNCTION()
    void FinishLevelUps()
    {
        AGothicCharacterState hero = FCharacterUniqueName(n"Hero").CharacterState;
        const UWorldDefinition world = AG1RGameState::GetWorldDefinition(GetWorld());
        if (hero == nullptr || world == nullptr)
            return;
        float32 factor = 1.0f; // the difficulty's share, as the game applies it
        UDifficultyManager difficulty = UDifficultyManager::Get();
        if (difficulty != nullptr && difficulty.GetProgressionDifficultySettings() != nullptr)
            factor = difficulty.GetProgressionDifficultySettings().GetLevelUpXPMultiplier();
        int level = Math::RoundToInt(hero.GetLevelAttribute());
        int xp = int(hero.GetExperienceAttribute());
        if (xp < int(world.ExperienceRequiredForLevel(level + 1) * factor) || (level == NudgedLevel && xp == NudgedXp))
            return;
        NudgedLevel = level;
        NudgedXp = xp;
        EmptyGains++;
        hero.GiveExperience(0);
    }

    // Thorus has one routine: 08:00 to 22:00 at the castle gate. Players report him gone from there for days,
    // which blocks the Old Camp start (Steam thread 563658656216022626; the cause is in the engine and was
    // not reproduced, so this is a blind repair). During guard hours, nine checks in a row (90 s) that find
    // him more than 15 m from the gate: the game's own teleport puts him back on his post and routine.
    // Fights, talks and a beaten Thorus are left alone.
    int ThorusAway = 0;

    UFUNCTION()
    void ReturnThorusToGate()
    {
        AGothicNPCState thorus = FCharacterUniqueName(n"OC_GRD_Thorus_200").NPCState;
        FInteractionSpotHandle post(n"FP_OC_GUARDPASSAGE_20");
        int hour = UGameTimeSubsystem::Get().GetCurrentClockTime().GetHour();
        bool away = false;
        if (IsValid(thorus) && post.IsValid() && hour >= 9 && hour < 21
            && !thorus.IsDead() && !thorus.RemovedFromWorld
            && thorus.HasAssignedDailyRoutine(UDailyRoutine_OC_GRD_Thorus_200_Start)
            && !thorus.HasGameplayTag(GameplayTag::State_Combat) && !thorus.HasGameplayTag(GameplayTag::State_Defeated)
            && !thorus.HasGameplayTag(GameplayTag::State_Conversation))
        {
            // when the hero comes near, Thorus appears in the castle yard about 29 m away and walks out to
            // the gate within 30 s (self-test 2026-11-11), so only a long absence counts
            away = (thorus.GetActorLocation() - post.Transform.Location).Size() > 1500;
        }
        ThorusAway = away ? ThorusAway + 1 : 0;
        if (ThorusAway < 9)
            return;
        ThorusAway = 0;
        thorus.TeleportToWaypointAndExchangeDailyRoutineToClass(UDailyRoutine_OC_GRD_Thorus_200_Start, n"FP_OC_GUARDPASSAGE_20");
    }

    // The great invocation starts at night once Y'Berion and Cor Kalom stand on the temple square. Players who went questing
    // after handing in the eggs find both still in Cor Kalom's lab days later (2009Account, Nexus 700, 2026-12-29; Steam
    // threads 564785528365438941, 581681621355237026, 572668602724913966). Left alone in a test they were late (Y'Berion
    // until 23:00, Kalom until noon) but came, so what keeps them there for good is unknown and this is a blind repair too:
    // 24 checks in a row (4 minutes; Kalom's potions and the walk take about 2.5) with one of them missing.
    int GurusMissing = 0;

    UFUNCTION()
    void BringGurusToInvocation()
    {
        // only the hero's own talks and cutscenes make it wait: the two may be stuck in a talk with each other
        AGothicCharacterState hero = FCharacterUniqueName(n"Hero").CharacterState;
        if (hero == nullptr || hero.HasGameplayTag(GameplayTag::State_Conversation) || hero.HasGameplayTag(GameplayTag::State_Cinematic))
            return;
        bool kalom = MissingAtInvocation(n"SC_GUR_CorKalom_1201", n"FP_SC_CALL_SLEEPER_LEFT");
        bool yberion = MissingAtInvocation(n"SC_GUR_YBerion_1200", n"FP_SC_CALL_SLEEPER");
        GurusMissing = kalom || yberion ? GurusMissing + 1 : 0;
        if (GurusMissing < 24)
            return;
        GurusMissing = 0;
        if (kalom)
            FCharacterUniqueName(n"SC_GUR_CorKalom_1201").NPCState.TeleportToWaypointAndExchangeDailyRoutineToClass(UDailyRoutine_SC_GUR_CorKalom_1201_Callsleeper, n"FP_SC_CALL_SLEEPER_LEFT");
        if (yberion)
            FCharacterUniqueName(n"SC_GUR_YBerion_1200").NPCState.TeleportToWaypointAndExchangeDailyRoutineToClass(UDailyRoutine_SC_GUR_YBerion_1200_Callsleeper, n"FP_SC_CALL_SLEEPER");
    }

    bool MissingAtInvocation(FName Guru, FName Spot)
    {
        AGothicNPCState npc = FCharacterUniqueName(Guru).NPCState;
        FInteractionSpotHandle place(Spot);
        return G1R::Quest::SwampCamp_SCCHAPTER2_GREAT_INVOCATION_GREAT_INVOCATION_OBJ_PARTICIPATE.IsRunning()
            && IsValid(npc) && place.IsValid() && !npc.IsDead() && !npc.RemovedFromWorld
            && !npc.HasGameplayTag(GameplayTag::State_Combat) && !npc.HasGameplayTag(GameplayTag::State_Defeated)
            && (npc.GetActorLocation() - place.Transform.Location).Size() > 1000; // the ceremony wants them within 10 m
    }

    // Kalom's templars in the Sleeper Temple belong to the Sleeper guild (enemy to everyone else, friends among
    // themselves). In a save from an older game version two of them on the stairs still had the Swamp Camp
    // guild (Shifroval's save 460: Templar05 and Templar06): friends of the hero, and they fought their own.
    void RestoreTempleTemplarGuild()
    {
        TArray<FName> names;
        names.Add(n"ST_TPL_Templar01_1447");
        names.Add(n"ST_TPL_Templar02_1448");
        names.Add(n"ST_TPL_Templar03_1449");
        names.Add(n"ST_TPL_Templar04_1450");
        names.Add(n"ST_TPL_Templar05_1451");
        names.Add(n"ST_TPL_Templar06_1452");
        names.Add(n"ST_TPL_Templar08_1454");
        names.Add(n"ST_TPL_Templar09_1456");
        names.Add(n"ST_TPL_Templar10_1457");
        names.Add(n"ST_TPL_Templar11_1458");
        names.Add(n"ST_TPL_Templar12_1459");
        names.Add(n"ST_TPL_Templar13_1460");
        for (FName name : names)
        {
            AGothicNPCState templar = FCharacterUniqueName(name).NPCState;
            if (IsValid(templar) && !templar.IsDead() && !templar.HasGameplayTag(GameplayTag::Guild_SleeperTemple))
                templar.SetTrueGuild(UGE_SleeperTemple);
        }
    }

    // the arena talk makes the opponent unlootable until his win/lose talk; duels that never got it kept that
    void MakeArenaFightersLootable()
    {
        G1R::UStoryG1R story = G1R::UStoryG1R::Get();
        AGothicCharacterState kirgo = FCharacterUniqueName(n"OC_GRD_Kirgo_251").CharacterState;
        if (story.Kirgo_Charged <= 0 && kirgo != nullptr && kirgo.IsUnlootable())
            kirgo.MakeLootable();
        AGothicCharacterState kharim = FCharacterUniqueName(n"OC_SLD_Kharim_729").CharacterState;
        if (story.Kharim_Charged <= 0 && kharim != nullptr && kharim.IsUnlootable())
            kharim.MakeLootable();
        AGothicCharacterState hanis = FCharacterUniqueName(n"SC_TPL_GorHanis_1422").CharacterState;
        if (story.GorHanis_Charged <= 0 && hanis != nullptr && hanis.IsUnlootable())
            hanis.MakeLootable();
    }

    // Dusty's escort put Melvin on a "wait for Dusty" spot by Kadar's sermon place; nothing sent him
    // back to Tondral's sermons once Dusty arrived
    void ReturnMelvinToSermons()
    {
        UQuest escort = G1R::Quest::SwampCamp_SCCHAPTER1_RECRUITDUSTY_RECRUITDUSTY_OBJ_ESCORT;
        AGothicCharacterState melvin = FCharacterUniqueName(n"SC_VLK_Melvin_582").CharacterState;
        if (escort == nullptr || !escort.HasSucceeded() || melvin == nullptr || melvin.IsDead())
            return;
        if (melvin.HasAssignedDailyRoutine(UDailyRoutine_SC_VLK_Melvin_582_WaitDusty))
            melvin.ExchangeDailyRoutineToClass(UDailyRoutine_SC_VLK_Melvin_582_Start);
    }

    // Cor Angar's chapter 3 talk sent Ghorim back to the herb smasher Harlok had taken over for him
    void RelieveGhorimAgain()
    {
        UQuest harlok = G1R::Quest::SwampCamp_SCCHAPTER1_GHORIMSRELIEF_GHORIMSRELIEF_OBJ_HARLOK;
        AGothicCharacterState ghorim = FCharacterUniqueName(n"SC_NOV_Ghorim_1310").CharacterState;
        if (harlok == nullptr || !harlok.HasSucceeded() || ghorim == nullptr || ghorim.IsDead())
            return;
        if (G1R::UStoryG1R::Get().HasReachedChapter(3) && ghorim.HasAssignedDailyRoutine(UDailyRoutine_SC_NOV_Ghorim_1310_Start))
            ghorim.ExchangeDailyRoutineToClass(UDailyRoutine_SC_NOV_Ghorim_1310_Sleep);
    }

    // Stone's master lesson teaches each weapon's smithing and sharpening recipe together; saves that took it
    // before game 1.0.4 got only the smithing half for the Warder's Sword and the Light Battleaxe
    void RestoreStoneSharpening()
    {
        AGothicCharacterState hero = FCharacterUniqueName(n"Hero").CharacterState;
        if (hero == nullptr)
            return;
        if (hero.HasLearnedRecipe(UReMi_Smith_1H_Sword_03) && !hero.HasLearnedRecipe(UReMw_1H_Sword_03))
            hero.LearnRecipe(UReMw_1H_Sword_03);
        if (hero.HasLearnedRecipe(UReMi_Smith_2H_Axe_Light_01) && !hero.HasLearnedRecipe(UReMw_2H_Axe_Light_01))
            hero.LearnRecipe(UReMw_2H_Axe_Light_01);
    }

    // the guards and Bartholo told to wait in the castle yard for the Fire Mages were never sent back
    // after the massacre (FireMagesCinematic skips them); three of them stood there for the rest of the game
    // Cor Angar's talk has novices 16, 24 and 43 listen to Baal Tyon all day. The camp split moves Tyon to
    // Cor Kalom's camp and leaves them listening to his empty spot (tracker 119).
    void RestoreTyonListeners()
    {
        AGothicCharacterState tyon = FCharacterUniqueName(n"SC_GUR_BaalTyon_1210").CharacterState;
        if (tyon == nullptr || !tyon.HasAssignedDailyRoutine(UDailyRoutine_SC_GUR_BaalTyon_1210_CampDivided))
            return;
        AGothicCharacterState nov16 = FCharacterUniqueName(n"SC_NOV_Novice16_1323").CharacterState;
        if (nov16 != nullptr && nov16.HasAssignedDailyRoutine(UDailyRoutine_SC_NOV_Novice16_1323_AfterTalkingToAngar))
            nov16.ExchangeDailyRoutineToClass(UDailyRoutine_SC_NOV_Novice16_1323_Start);
        AGothicCharacterState nov24 = FCharacterUniqueName(n"SC_NOV_Novice24_1335").CharacterState;
        if (nov24 != nullptr && nov24.HasAssignedDailyRoutine(UDailyRoutine_SC_NOV_Novice24_1335_AfterTalkingToAngar))
            nov24.ExchangeDailyRoutineToClass(UDailyRoutine_SC_NOV_Novice24_1335_Start);
        AGothicCharacterState nov43 = FCharacterUniqueName(n"SC_NOV_Novice43_1355").CharacterState;
        if (nov43 != nullptr && nov43.HasAssignedDailyRoutine(UDailyRoutine_SC_NOV_Novice43_1355_AfterTalkingToAngar))
            nov43.ExchangeDailyRoutineToClass(UDailyRoutine_SC_NOV_Novice43_1355_Start);
    }

    void RestoreYardGuards()
    {
        if (G1R::UStoryG1R::Get().FireMagesDead != 1)
            return;
        AGothicCharacterState skip = FCharacterUniqueName(n"OCR_GRD_Skip_211").CharacterState;
        if (skip != nullptr && skip.HasAssignedDailyRoutine(UDailyRoutine_OCR_GRD_Skip_211_WaitYard))
            skip.ExchangeDailyRoutineToClass(UDailyRoutine_OCR_GRD_Skip_211_Start);
        AGothicCharacterState guard15 = FCharacterUniqueName(n"OC_GRD_Guard15_231").CharacterState;
        if (guard15 != nullptr && guard15.HasAssignedDailyRoutine(UDailyRoutine_OC_GRD_Guard15_231_WaitYard))
            guard15.ExchangeDailyRoutineToClass(UDailyRoutine_OC_GRD_Guard15_231_Start);
        AGothicCharacterState guard26 = FCharacterUniqueName(n"OC_GRD_Guard26_252").CharacterState;
        if (guard26 != nullptr && guard26.HasAssignedDailyRoutine(UDailyRoutine_OC_GRD_Guard26_252_WaitYard))
            guard26.ExchangeDailyRoutineToClass(UDailyRoutine_OC_GRD_Guard26_252_Start);
        AGothicCharacterState guard16 = FCharacterUniqueName(n"OC_GRD_Guard16_232").CharacterState;
        if (guard16 != nullptr && guard16.HasAssignedDailyRoutine(UDailyRoutine_OC_GRD_Guard16_232_WaitYard))
            guard16.ExchangeDailyRoutineToClass(UDailyRoutine_OC_GRD_Guard16_232_Start);
        AGothicCharacterState guard09 = FCharacterUniqueName(n"OC_GRD_Guard09_225").CharacterState;
        if (guard09 != nullptr && guard09.HasAssignedDailyRoutine(UDailyRoutine_OC_GRD_Guard09_225_WaitYard))
            guard09.ExchangeDailyRoutineToClass(UDailyRoutine_OC_GRD_Guard09_225_Start);
        AGothicCharacterState guard11 = FCharacterUniqueName(n"OC_GRD_Guard11_227").CharacterState;
        if (guard11 != nullptr && guard11.HasAssignedDailyRoutine(UDailyRoutine_OC_GRD_Guard11_227_WaitYard))
            guard11.ExchangeDailyRoutineToClass(UDailyRoutine_OC_GRD_Guard11_227_Start);
        AGothicCharacterState bartholo = FCharacterUniqueName(n"OC_EBR_Bartholo_106").CharacterState;
        if (bartholo != nullptr && bartholo.HasAssignedDailyRoutine(UDailyRoutine_OC_EBR_Bartholo_106_WaitYard))
            bartholo.ExchangeDailyRoutineToClass(UDailyRoutine_OC_EBR_Bartholo_106_Start);
    }

    // Mud's orc graveyard escort lines need Mud_OrcGraveyard == 1; staying with Kalom's people never reset it,
    // so he kept repeating them in their camp
    void StopMudEscortTalk()
    {
        AGothicCharacterState mud = FCharacterUniqueName(n"OC_VLK_Mud_574").CharacterState;
        if (mud == nullptr || G1R::UStoryG1R::Get().Mud_OrcGraveyard != 1)
            return;
        if (mud.HasAssignedDailyRoutine(UDailyRoutine_OC_VLK_Mud_574_Kalomists))
            G1R::UStoryG1R::Get().Mud_OrcGraveyard = 0;
    }

    // Silas turned in to the Rice Lord after Lares' join talk stayed in the tavern for good: only that talk
    // removed him (silas-removed-after-turn-in); the game's own RemoveSilas does nothing twice
    void RemoveTurnedInSilas()
    {
        G1R::UStoryG1R story = G1R::UStoryG1R::Get();
        if (story == nullptr || story.SilasGuilty != 1 || story.SilasRemoved != 0)
            return;
        story.RemoveSilas();
    }

    // the escort out of the Old Camp ends with Stone leaving the party; saves where that talk broke off kept
    // him in it after the quest (the Stone migration only fixes his routine, it can't reach the party)
    void RemoveStoneFromParty()
    {
        UQuest freeStone = G1R::Quest::OldCamp_OCCHAPTER5_FORGEDRIVALRIES_3_FORGEDRIVALRIES_3_OBJ_FREESTONE;
        AGothicCharacterState hero = FCharacterUniqueName(n"Hero").CharacterState;
        AGothicCharacterState stone = FCharacterUniqueName(n"OCR_GRD_Stone_219").CharacterState;
        if (freeStone == nullptr || !freeStone.HasSucceeded() || hero == nullptr || stone == nullptr)
            return;
        if (stone.IsInPartyWith(hero))
            stone.LeavePartyOf(hero);
    }

    // Stone's escort may end in the abandoned house behind the tower cellar's secret tunnel, but only Milten ever
    // opens its door, the hero can't use the torch beside it, and in some saves it is shut (cesarztemeri, Nexus
    // 700 comment 182716368). IsDoorOpen says true for a door nobody has moved yet, so it can't be asked here.
    bool bStoneTunnelOpen = false;

    UFUNCTION()
    void OpenStoneTunnel()
    {
        AGothicCharacterState hero = FCharacterUniqueName(n"Hero").CharacterState;
        UQuest escort = G1R::Quest::OldCamp_OCCHAPTER5_FORGEDRIVALRIES_3_FORGEDRIVALRIES_3_OBJ_ESCORT;
        if (bStoneTunnelOpen || hero == nullptr || escort == nullptr || escort.GetState() != EQuestState::Running
            || (hero.GetActorLocation() - FVector(107625, -104136, -5756)).Size() > 3000) // the door has to be loaded
            return;
        UPuzzlesSubsystem::GlobalOpenDoorWorld(GetWorld(), n"OldCampTowerSecretDoorTrigger");
        bStoneTunnelOpen = true;
    }

    // Gomez gets story immortality at the game start and only the Fire Mages cinematic removes it; if that
    // was missed he could be beaten down but never killed in chapter 5
    void MakeGomezMortal()
    {
        AGothicCharacterState gomez = FCharacterUniqueName(n"OC_EBR_Gomez_100").CharacterState;
        if (G1R::UStoryG1R::Get().FireMagesDead <= 0 || gomez == nullptr || gomez.IsDead() || !gomez.IsImmortal())
            return;
        gomez.RemoveImmortality();
    }

    // Jackal's Free Mine talk sent Gorn along without the flag every Gorn talk at the mine needs, so he waited
    // at the entrance for good (fix gorn-freemine-jackal); only that path leaves him on these routines without it
    void LetGornTalkAtFreeMine()
    {
        G1R::UStoryG1R story = G1R::UStoryG1R::Get();
        AGothicCharacterState gorn = FCharacterUniqueName(n"NC_SLD_Gorn_699").CharacterState;
        if (story == nullptr || story.Gorn_JoinedForFM != 0 || story.Freemine_Recovered != 0 || gorn == nullptr || gorn.IsDead())
            return;
        if (gorn.HasAssignedDailyRoutine(UDailyRoutine_NC_SLD_Gorn_699_Followtofmc) || gorn.HasAssignedDailyRoutine(UDailyRoutine_NC_SLD_Gorn_699_Waitfmc))
            story.Gorn_JoinedForFM = 1;
    }

    // after the Fire Mages die, a New Camp rogue waits at the road for the news; only Saturas' report talk
    // sends him home, and that talk is skipped once the search for Xardas has started
    void SendRogue04Home()
    {
        UQuest findXardas = G1R::Quest::NewCamp_NCCHAPTER4_FINDXARDAS;
        AGothicCharacterState rogue = FCharacterUniqueName(n"NC_ORG_Rogue04_807").CharacterState;
        if (findXardas == nullptr || !findXardas.HasBeenStarted() || rogue == nullptr || rogue.IsDead())
            return;
        if (!rogue.HasAssignedDailyRoutine(UDailyRoutine_NC_ORG_Rogue04_807_WaitFM))
            return;
        rogue.ExchangeDailyRoutineToClass(UDailyRoutine_NC_ORG_Rogue04_807_Start);
    }

    // Huno kept Stone's key sketch after looking at it, so Darrion's key topic (needs the sketch) never
    // showed. While the key is still to be had from Darrion, the hero gets the sketch back.
    void RestoreStoneSketch()
    {
        AGothicCharacterState hero = FCharacterUniqueName(n"Hero").CharacterState;
        UQuest askDarrion = G1R::Quest::OldCamp_OCCHAPTER5_FORGEDRIVALRIES_3_FORGEDRIVALRIES_3_OBJ_ASKDARRIONKEY;
        UQuest gomezKey = G1R::Quest::OldCamp_OCCHAPTER5_FORGEDRIVALRIES_3_FORGEDRIVALRIES_3_OBJ_GETGOMEZKEY;
        if (hero == nullptr || askDarrion == nullptr || askDarrion.GetState() != EQuestState::Running)
            return;
        if (gomezKey != nullptr && gomezKey.HasSucceeded())
            return;
        // Huno's "Hmm, a key" comes right after the hero hands him the sketch
        if (!hero.HasListenedTo(LocText("TEXT_WIP_QVABRVD_20241212_103047")))
            return;
        if (hero.HasItem(UItMs_StoneSketch, 1, 0) || hero.HasItem(UItKe_Dungeonkey, 1, 0))
            return;
        hero.AddItemToInventory(UItMs_StoneSketch, 1);
    }

    // since 1.1 Thorus's bandit camp quest showed up failed after loading a save, long before the Fire
    // Mages die: the game's migration read the unset FireMagesDead as -1 (fixed by the migration patch
    // since 1.0.5). Saves it already failed: its only real fails are the Fire Mage murder (sets
    // FireMagesDead) and asking Lee for work, so any other fail runs the quest again.
    void RestartBanditsCamp()
    {
        UQuest quest = G1R::Quest::OldCamp_OCCHAPTER3_OCBANDITSCAMP;
        AGothicCharacterState hero = FCharacterUniqueName(n"Hero").CharacterState;
        if (quest == nullptr || hero == nullptr || quest.GetState() != EQuestState::Failed)
            return;
        if (G1R::UStoryG1R::Get().FireMagesDead != 0)
            return;
        // "Do you have any more work for me?" to Lee fails it on purpose
        if (hero.HasListenedTo(LocText("TEXT_WIP_VFCKUON_20241203_110351")))
            return;
        quest.RestartQuest();
    }

    // chapter 4: Saturas sends Lee to the bridge for his talk about his past, but finding Xardas (or the
    // Lee/Saturas briefing playing late) sent him home first and the talk was lost. Back to the bridge
    // until the talk has happened.
    void ReturnLeeToBridge()
    {
        AGothicCharacterState hero = FCharacterUniqueName(n"Hero").CharacterState;
        AGothicCharacterState lee = FCharacterUniqueName(n"NC_SLD_Lee_700").CharacterState;
        if (hero == nullptr || lee == nullptr || lee.IsDead() || G1R::UStoryG1R::Get().Saturas_BringFoci != 5)
            return;
        if (!hero.HasListenedTo(LocText("INFO_SATURAS_AMBUSH_14_01")))
            return;
        if (hero.HasKnowledgeOf(G1R::Conversation::UChoiceLee149223)
            || hero.HasListenedTo(LocText("SLD_700_LEE_DAMNPAST_INFO_08_02"))
            || lee.HasAssignedDailyRoutine(UDailyRoutine_NC_SLD_Lee_700_Damnpast))
            return;
        lee.ExchangeDailyRoutineToClass(UDailyRoutine_NC_SLD_Lee_700_Damnpast);
    }

    // only Lee's beer talk sends him home from the dam, and it hides once started (report by Zefir015):
    // if he is still on Damnpast after that, or Saturas' talk after the massacre sent him back, return him home
    void SendLeeHomeFromDam()
    {
        AGothicCharacterState hero = FCharacterUniqueName(n"Hero").CharacterState;
        AGothicCharacterState lee = FCharacterUniqueName(n"NC_SLD_Lee_700").CharacterState;
        if (hero == nullptr || lee == nullptr || lee.IsDead() || !hero.HasKnowledgeOf(G1R::Conversation::UChoiceLee149223))
            return;
        if (lee.HasAssignedDailyRoutine(UDailyRoutine_NC_SLD_Lee_700_Damnpast) && !lee.HasGameplayTag(GameplayTag::State_Conversation))
            lee.ExchangeDailyRoutineToClass(UDailyRoutine_NC_SLD_Lee_700_Start);
    }

    // before 1.1 Cavalorn's fourth bestiary lesson could take the razor plate skill away again. The loot
    // window also hides the plates unless the basic scutes skill is learned too (self-test 2026-11-07:
    // master alone = claws only, basic + master = plates), so a hero with only the master skill gets both.
    // Basic goes first: learning it after the master skill may remove that again (its remove tag is the parent).
    // Not a save migration: AddSkillEffectToPlayer there did not give the skill (self-test 2026-11-04).
    void RestoreRazorPlates()
    {
        UQuest lesson = G1R::Quest::ValleyOfMines_VoMCHAPTER3_BESTIARY_3_BESTIARY_3_OBJ_HARVESTSCUTES;
        AGothicCharacterState hero = FCharacterUniqueName(n"Hero").CharacterState;
        if (hero == nullptr)
            return;
        bool master = hero.HasLearnedSkill(UGE_Skill_Hunting_Scutes_Master) || (lesson != nullptr && lesson.HasSucceeded());
        if (!master || (hero.HasLearnedSkill(UGE_Skill_Hunting_Scutes_Master) && hero.HasLearnedSkill(UGE_Skill_Hunting_Scutes_Trained)))
            return;
        if (!hero.HasLearnedSkill(UGE_Skill_Hunting_Scutes_Trained))
            hero.LearnSkillForFree(UGE_Skill_Hunting_Scutes_Trained);
        if (!hero.HasLearnedSkill(UGE_Skill_Hunting_Scutes_Master))
            hero.LearnSkillForFree(UGE_Skill_Hunting_Scutes_Master);
    }

    // the guard rank-up failed (the hero became a Fire Mage) while the recruited diggers were
    // following him: they kept following forever. Diggers hit in the rank-up fight also kept following
    // after it succeeded. Only these diggers use the generic follow routine.
    void ReleaseDiggers()
    {
        UQuest rankUp = G1R::Quest::OldCamp_OCCHAPTER3_RANKUPGUARD;
        if (rankUp == nullptr || (rankUp.GetState() != EQuestState::Failed && !rankUp.HasSucceeded()))
            return;
        G1R::UStoryG1R::Get().ReturnToDefaultDailyroutine();
    }

    // the Sunken Tower door shuts when the demon lord fight starts and opens when he dies; in some
    // saves it stayed shut after his death, locking the Demon Summoner robe in
    void OpenDemonLordDoor()
    {
        UWorld world = GetWorld();
        if (!AG1RGameState::IsDoorClosedWorld(world, n"Demon_Lord_Door"))
            return;
        bool dead = false;
        for (AGothicCharacterState lord : AGothicCharacterState::FindAllByUniqueName(n"DemonLord"))
        {
            if (IsValid(lord.NPCState) && lord.NPCState.RemovedFromWorld)
                continue;
            if (!lord.IsDead())
                return;
            dead = true;
        }
        if (dead)
            UPuzzlesSubsystem::GlobalOpenDoorWorld(world, n"Demon_Lord_Door");
    }

    // Books: each page is drawn into the book's texture once, when it is set (ABookCaptureActor::EnsureWidgetSet,
    // exe 1.1). Pictures load in the background and arrive after that one draw, story pictures mostly never
    // (they need PrepareStoryAssetForLoad first), and wrapped text gets its height on a first layout pass, so
    // later pages show blank pictures and overlapping paragraphs. After every page turn, once the book is at
    // rest, load the pictures, hand them to the page entries ("Set Image", the entry blueprint's own function)
    // and draw the two pages again; a few times, as the first call only starts the loads.
    ABookCaptureActor BookShown;
    int BookLeftPage = -1;
    int BookPassesLeft = 0;

    UFUNCTION()
    void RepairBookPages()
    {
        UHUDAnimatedBookUIController ctl = UHUDAnimatedBookUIController::Get();
        UAnimatedBookUIWidget w = ctl != nullptr ? ctl.GetAnimatedBookUIWidget() : nullptr;
        EGetBookCaptureActorValidResult res;
        ABookCaptureActor cap = w != nullptr ? w.GetBookCaptureActor(res) : nullptr;
        // anim states 2 Opened and 4 SwitchedPage = at rest; never draw during opening, a turn or closing
        int state = cap != nullptr ? int(cap.GetAnimState()) : -1;
        if (state != 2 && state != 4)
        {
            if (cap == nullptr)
                BookShown = nullptr;
            return;
        }
        if (cap != BookShown || cap.m_CurrentLeftPage != BookLeftPage)
        {
            BookShown = cap;
            BookLeftPage = cap.m_CurrentLeftPage;
            BookPassesLeft = 5;
        }
        if (BookPassesLeft <= 0)
            return;
        BookPassesLeft--;

        // the page lists: each entry widget's outer is its page's WidgetTree, the list in it is "ListView_39"
        TArray<UUserWidget> all;
        TSubclassOf<UUserWidget> anyClass = UUserWidget::StaticClass();
        Widget::GetAllWidgetsOfClass(all, anyClass, false);
        TArray<UListView> views;
        for (UUserWidget entry : all)
        {
            if (entry == nullptr || !entry.GetClass().GetName().ToString().StartsWith("W_AnimatedBook_Page_Content"))
                continue;
            UObject tree = entry.GetOuter();
            UListView lv = tree != nullptr ? Cast<UListView>(FindObject(tree, "ListView_39")) : nullptr;
            if (lv != nullptr && !views.Contains(lv))
                views.Add(lv);
        }
        for (UListView lv : views)
        {
            TArray<UObject> items = lv.GetListItems();
            TArray<UUserWidget> entries = lv.GetDisplayedEntryWidgets();
            for (int k = 0; k < items.Num() && k < entries.Num(); k++)
            {
                UDocumentElementImage img = Cast<UDocumentElementImage>(items[k]);
                if (img == nullptr || entries[k] == nullptr)
                    continue;
                UAlkimiaStoryAssets::PrepareStoryAssetForLoad(img.Image.ToSoftObjectPath());
                UTexture2D tex = FAssetPreload::BlockingLoad(img.Image);
                if (tex == nullptr)
                    continue;
                FUPSetBookImage setImage;
                setImage.BindUFunction(entries[k], n"Set Image");
                setImage.ExecuteIfBound(tex, FLinearColor(1, 1, 1, 1));
            }
        }
        if (cap.m_LeftPageWidget != nullptr)
            cap.EnsureWidgetSet(EBookCapturePage(1), cap.m_LeftPageWidget, false);
        if (cap.m_RightPageWidget != nullptr)
            cap.EnsureWidgetSet(EBookCapturePage(2), cap.m_RightPageWidget, false);
    }
}

// the Sleeper summoning failed the swampweed quests even when they were already done
class UUPMigration_SwampweedQuestsFailed : UGothicSavegameMigrationScript
{
    UFUNCTION(BlueprintOverride)
    bool Migrate()
    {
        bool changed = false;
        if (IsQuestInState(G1R::Quest::UQuest_SwampCamp_SCCHAPTER1_DRUGMONOPOL, EQuestState::Failed)
            && IsQuestInState(G1R::Quest::UQuest_SwampCamp_SCCHAPTER1_DRUGMONOPOL_DRUGMONOPOL_OBJ_REPORT, EQuestState::Succeeded))
        {
            SetQuestState(G1R::Quest::UQuest_SwampCamp_SCCHAPTER1_DRUGMONOPOL, EQuestState::Succeeded);
            changed = true;
        }
        if (IsQuestInState(G1R::Quest::UQuest_SwampCamp_SCCHAPTER2_KRAUTBOTE, EQuestState::Failed)
            && IsQuestInState(G1R::Quest::UQuest_SwampCamp_SCCHAPTER2_KRAUTBOTE_KRAUBOTE_OBJ_RETURN, EQuestState::Succeeded))
        {
            SetQuestState(G1R::Quest::UQuest_SwampCamp_SCCHAPTER2_KRAUTBOTE, EQuestState::Succeeded);
            changed = true;
        }
        return changed;
    }
}

// after the escort out of the Old Camp Stone kept his follow routine; like the game's own
// StoneWrongRoutineAfterFree repair, he gets the routine and guild of the camp he agreed to
class UUPMigration_StoneStillFollowing : UGothicSavegameMigrationScript
{
    UFUNCTION(BlueprintOverride)
    bool Migrate()
    {
        if (!IsQuestInState(G1R::Quest::UQuest_OldCamp_OCCHAPTER5_FORGEDRIVALRIES_3_FORGEDRIVALRIES_3_OBJ_FREESTONE, EQuestState::Succeeded))
            return false;
        FName stone;
        if (!FindGlobalIDForCharacter(UCharacterDefinition_Human_OCR_GRD_Stone_219, stone))
            return false;
        if (!HasNPCDailyRoutine(stone, UDailyRoutine_OCR_GRD_Stone_219_FollowHero))
            return false;

        // a story value that was never set reads -1 here, not 0
        if (GetStoryValueInt32(G1R::UStoryG1R, n"ForgedRivalries3_StoneKnowsDarrionAccept") > 0)
        {
            SetNPCDailyRoutine(stone, UDailyRoutine_OCR_GRD_Stone_219_ScNew);
            SetGuildEffectOfCharacter(stone, UGE_Guild_Human_SwampCamp_Novice);
        }
        else
        {
            SetNPCDailyRoutine(stone, UDailyRoutine_OCR_GRD_Stone_219_NcNew);
            SetGuildEffectOfCharacter(stone, UGE_Guild_Human_NewCamp_Scraper);
        }
        return true;
    }
}

// saves from before 1.0.4 that joined the Old Camp or the Brotherhood kept the New Camp's convoy
// quest running; joining fails it since 1.0.4
class UUPMigration_ConvoyAfterJoining : UGothicSavegameMigrationScript
{
    UFUNCTION(BlueprintOverride)
    bool Migrate()
    {
        if (!IsQuestInState(G1R::Quest::UQuest_NewCamp_NCCHAPTER1_CONVOY, EQuestState::Running))
            return false;
        if (!IsQuestInState(G1R::Quest::UQuest_OldCamp_OCCHAPTER1_JOINOC, EQuestState::Succeeded)
            && !IsQuestInState(G1R::Quest::UQuest_SwampCamp_SCCHAPTER1_JOINPSI, EQuestState::Succeeded))
            return false;
        SetQuestState(G1R::Quest::UQuest_NewCamp_NCCHAPTER1_CONVOY, EQuestState::Failed);
        return true;
    }
}

// joining the New Camp cleared Thorus' castle permission but kept "amulet already shown", which hides
// both amulet topics for good (thorus-amulet-after-joining-nc; Steam thread 738188080312295891)
class UUPMigration_ThorusAmuletAfterJoiningNC : UGothicSavegameMigrationScript
{
    UFUNCTION(BlueprintOverride)
    bool Migrate()
    {
        // an unset story value reads -1 here
        if (GetStoryValueInt32(G1R::UStoryG1R, n"Thorus_AmuletShown") <= 0
            || GetStoryValueInt32(G1R::UStoryG1R, n"Thorus_Permission_Exterior") > 0)
            return false;
        SetStoryValueInt32(G1R::UStoryG1R, n"Thorus_AmuletShown", 0);
        return true;
    }
}

// Corristo's last talk shut the castle gate before the massacre (castle-gate-open-until-massacre); a hero who
// had walked out could not get back to the cinematic. While the Fire Mages live, guard 222 goes back to his patrol.
class UUPMigration_CastleGateShutBeforeMassacre : UGothicSavegameMigrationScript
{
    UFUNCTION(BlueprintOverride)
    bool Migrate()
    {
        // an unset story value reads -1 here
        if (GetStoryValueInt32(G1R::UStoryG1R, n"FireMagesDead") > 0)
            return false;
        FName guard;
        if (!FindGlobalIDForCharacter(UCharacterDefinition_Human_OC_GRD_Guard07_222, guard)
            || !HasNPCDailyRoutine(guard, UDailyRoutine_OC_GRD_Guard07_222_FMTaken))
            return false;
        SetNPCDailyRoutine(guard, UDailyRoutine_OC_GRD_Guard07_222_Start);
        return true;
    }
}

// in chapter 3 the four friends (Diego, Milten, Gorn, Lester) move to the lighthouse and later to the
// focus preparation together; some saves kept Milten on his castle routine. He gets Diego's stage.
class UUPMigration_MiltenLeftInCastle : UGothicSavegameMigrationScript
{
    UFUNCTION(BlueprintOverride)
    bool Migrate()
    {
        FName milten;
        FName diego;
        if (!FindGlobalIDForCharacter(UCharacterDefinition_Human_OC_KDF_Milten, milten)
            || !FindGlobalIDForCharacter(UCharacterDefinition_Human_OC_STT_Diego, diego))
            return false;
        if (!HasNPCDailyRoutine(milten, UDailyRoutine_OC_KDF_Milten_Start) && !HasNPCDailyRoutine(milten, UDailyRoutine_OC_KDF_Milten_Smalltalk))
            return false;

        if (HasNPCDailyRoutine(diego, UDailyRoutine_OC_STT_Diego_LightHouse))
            SetNPCDailyRoutine(milten, UDailyRoutine_OC_KDF_Milten_LightHouse);
        else if (HasNPCDailyRoutine(diego, UDailyRoutine_OC_STT_Diego_PrepareFocus))
            SetNPCDailyRoutine(milten, UDailyRoutine_OC_KDF_Milten_PrepareFocus);
        else
            return false;
        return true;
    }
}

// reporting the fortress focus to Lester (or handing it to Saturas) puts him on his library routine
// with no check for the lighthouse meeting: done after the meeting was set up, he never left the
// fortress (Workshop report, 2026-11-05). While Diego still waits there, Lester goes back too.
class UUPMigration_LesterLeftInFortress : UGothicSavegameMigrationScript
{
    UFUNCTION(BlueprintOverride)
    bool Migrate()
    {
        // before the report he reads there on purpose, while the hero searches the library
        if (!IsQuestInState(G1R::Quest::UQuest_SwampCamp_SCCHAPTER3_FORTRESS_FORTRESS_OBJ_REPORT, EQuestState::Succeeded))
            return false;
        FName lester;
        FName diego;
        if (!FindGlobalIDForCharacter(UCharacterDefinition_Human_SC_NOV_Lester, lester)
            || !FindGlobalIDForCharacter(UCharacterDefinition_Human_OC_STT_Diego, diego))
            return false;
        if (!HasNPCDailyRoutine(lester, UDailyRoutine_SC_NOV_Lester_Book) || !HasNPCDailyRoutine(diego, UDailyRoutine_OC_STT_Diego_LightHouse))
            return false;
        SetNPCDailyRoutine(lester, UDailyRoutine_SC_NOV_Lester_LightHouse);
        return true;
    }
}

// Arena duels (Kirgo, Kharim, Gor Hanis): only the win/lose talk closes a challenge, and it shows for 60 s after
// the knockout. Before training-fight-leave the opponent froze before it; the fight itself is not saved either,
// so a duel still open when a save loads can never end. Such saves kept the challenge set for good: no rematch,
// the other two challenges blocked, Scatty's report missing, the other fighters stuck waiting at the arena.
// The result the Scatty quest recorded is applied as the talk would have; a duel nobody won is reset for a rematch.
class UUPMigration_ArenaDuelLeftOpen : UGothicSavegameMigrationScript
{
    UFUNCTION(BlueprintOverride)
    bool Migrate()
    {
        int kirgo = CloseDuel(n"Kirgo_Charged", n"Kirgo_Challenged", n"Kirgo_Win", n"Kirgo_Lose",
            IsQuestInState(G1R::Quest::UQuest_SCATTY_CHARGEKIRGO, EQuestState::Succeeded),
            IsQuestInState(G1R::Quest::UQuest_SCATTY_CHARGEKIRGO, EQuestState::Failed));
        if (kirgo == 2)
        {
            RemoveKnowledgeOfTopicFromCharacter(n"Hero", G1R::Conversation::UChoiceKirgoInarena);
            RemoveKnowledgeOfTopicFromCharacter(n"OC_GRD_Kirgo_251", G1R::Conversation::UChoiceKirgoInarena);
        }
        int kharim = CloseDuel(n"Kharim_Charged", n"Kharim_Challenged", n"Kharim_Win", n"Kharim_Lose",
            IsQuestInState(G1R::Quest::UQuest_SCATTY_CHARGEKHARIM, EQuestState::Succeeded),
            IsQuestInState(G1R::Quest::UQuest_SCATTY_CHARGEKHARIM, EQuestState::Failed));
        if (kharim == 2)
        {
            // his challenge is the "Gomez' ass" insult (by day) or the talk the next morning (Kharim_Night)
            SetStoryValueInt32(G1R::UStoryG1R, n"Kharim_Night", 0);
            RemoveKnowledgeOfTopicFromCharacter(n"Hero", G1R::Conversation::UChoiceKharimInarena);
            RemoveKnowledgeOfTopicFromCharacter(n"OC_SLD_Kharim_729", G1R::Conversation::UChoiceKharimInarena);
            RemoveKnowledgeOfTopicFromCharacter(n"Hero", G1R::Conversation::UChoiceKharimChargeInsultGomezass);
            RemoveKnowledgeOfTopicFromCharacter(n"OC_SLD_Kharim_729", G1R::Conversation::UChoiceKharimChargeInsultGomezass);
            RemoveKnowledgeOfTopicFromCharacter(n"Hero", G1R::Conversation::UChoiceKharim233117);
            RemoveKnowledgeOfTopicFromCharacter(n"OC_SLD_Kharim_729", G1R::Conversation::UChoiceKharim233117);
        }
        int hanis = CloseDuel(n"GorHanis_Charged", n"GorHanis_Challenged", n"GorHanis_Win", n"GorHanis_Lose",
            IsQuestInState(G1R::Quest::UQuest_SCATTY_CHARGEGORHANIS, EQuestState::Succeeded),
            IsQuestInState(G1R::Quest::UQuest_SCATTY_CHARGEGORHANIS, EQuestState::Failed));
        if (hanis == 2)
        {
            RemoveKnowledgeOfTopicFromCharacter(n"Hero", G1R::Conversation::UChoiceGorhanis616369);
            RemoveKnowledgeOfTopicFromCharacter(n"SC_TPL_GorHanis_1422", G1R::Conversation::UChoiceGorhanis616369);
            RemoveKnowledgeOfTopicFromCharacter(n"Hero", G1R::Conversation::UChoiceGorhanisCharge);
            RemoveKnowledgeOfTopicFromCharacter(n"SC_TPL_GorHanis_1422", G1R::Conversation::UChoiceGorhanisCharge);
        }
        if (kirgo + kharim + hanis == 0)
            return false;

        // a challenge puts the other fighters on _Wait (only challenges use it); the win/lose talk sends them back
        if (GetStoryValueInt32(G1R::UStoryG1R, n"Kirgo_Charged") <= 0 && GetStoryValueInt32(G1R::UStoryG1R, n"Kharim_Charged") <= 0
            && GetStoryValueInt32(G1R::UStoryG1R, n"GorHanis_Charged") <= 0)
        {
            FName id;
            if (FindGlobalIDForCharacter(UCharacterDefinition_Human_OC_GRD_Kirgo_251, id) && HasNPCDailyRoutine(id, UDailyRoutine_OC_GRD_Kirgo_251_Wait))
                SetNPCDailyRoutine(id, UDailyRoutine_OC_GRD_Kirgo_251_Start);
            if (FindGlobalIDForCharacter(UCharacterDefinition_Human_OC_SLD_Kharim_729, id) && HasNPCDailyRoutine(id, UDailyRoutine_OC_SLD_Kharim_729_Wait))
                SetNPCDailyRoutine(id, UDailyRoutine_OC_SLD_Kharim_729_Start);
            if (FindGlobalIDForCharacter(UCharacterDefinition_Human_SC_TPL_GorHanis_1422, id) && HasNPCDailyRoutine(id, UDailyRoutine_SC_TPL_GorHanis_1422_Wait))
                SetNPCDailyRoutine(id, UDailyRoutine_SC_TPL_GorHanis_1422_Start);
        }
        return true;
    }

    // 0: no open duel; 1: closed with the recorded result; 2: nobody was beaten, reset for a rematch
    int CloseDuel(FName charged, FName challenged, FName win, FName lose, bool won, bool lost)
    {
        // a story value that was never set reads -1 here, not 0
        if (GetStoryValueInt32(G1R::UStoryG1R, charged) <= 0 || GetStoryValueInt32(G1R::UStoryG1R, challenged) <= 0)
            return 0;
        SetStoryValueInt32(G1R::UStoryG1R, charged, 0);
        if (won || lost)
        {
            SetStoryValueInt32(G1R::UStoryG1R, won ? win : lose, 1);
            return 1;
        }
        SetStoryValueInt32(G1R::UStoryG1R, challenged, 0);
        return 2;
    }
}

// Before 1.0.9 (or without the patch) Gor Hanis's losing talk recorded a win, so Scatty praised the hero. A save whose
// hero had that talk and never the winning one gets the loss; what Scatty already said or approved stays. A rematch won
// without the winning talk (closed by the repair above) shows in the quest and keeps its win.
class UUPMigration_GorHanisLossRecordedAsWin : UGothicSavegameMigrationScript
{
    UFUNCTION(BlueprintOverride)
    bool Migrate()
    {
        if (GetStoryValueInt32(G1R::UStoryG1R, n"GorHanis_Win") <= 0
            || !HasCharacterKnowledgeOfTopic(n"Hero", G1R::Conversation::UChoiceGorHanis157958)
            || HasCharacterKnowledgeOfTopic(n"Hero", G1R::Conversation::UChoiceGorHanis157676)
            || IsQuestInState(G1R::Quest::UQuest_SCATTY_CHARGEGORHANIS, EQuestState::Succeeded))
            return false;
        SetStoryValueInt32(G1R::UStoryG1R, n"GorHanis_Win", 0);
        SetStoryValueInt32(G1R::UStoryG1R, n"GorHanis_Lose", 1);
        return true;
    }
}

// Jan's fist fights: only his win/lose talk (60 s after the knockout) sets Jan_Training back to 0, and the fight
// is not saved. Saves where it froze (or where the hero had beaten Jan before, which hides his lose talk) could
// never fight him again or get the master lesson.
class UUPMigration_JanFistFightLeftOpen : UGothicSavegameMigrationScript
{
    UFUNCTION(BlueprintOverride)
    bool Migrate()
    {
        if (GetStoryValueInt32(G1R::UStoryG1R, n"Jan_Training") <= 0)
            return false;
        SetStoryValueInt32(G1R::UStoryG1R, n"Jan_Training", 0);
        return true;
    }
}

// After the Fire Mages die, GuildRelations_AfterFireMagesDeath makes the New Camp and the Swamp Camp angry with
// every Old Camp guild, and the hero keeps his: a guard or Shadow hero had both camps angry with him all through
// chapter 4. They stay neutral to him, as before the massacre. Weight 6 beats the guild rule (4) but not the
// crime and story modifiers (1000+), so attacking or robbing them still counts.
class UUPRelationship_CampsNeutralToOldCampHero : UPersonalRelationshipModifier
{
    default Weight = 6.0f;
    default bApplicableWhenOtherIsPlayer = true;
    default bApplicableWhenOtherIsNPC = false;

    default ApplicableWhenSelfHasAllOf.AddTag(GameplayTag::Species_Human);
    default ApplicableWhenSelfHasAnyOf.AddTag(GameplayTag::Guild_Human_NewCamp);
    default ApplicableWhenSelfHasAnyOf.AddTag(GameplayTag::Guild_Human_SwampCamp);
    default NotApplicableWhenSelfHasAnyOf.AddTag(GameplayTag::Guild_Human_SwampCamp_Kalomnist);

    default ApplicableWhenOtherHasAnyOf.AddTag(GameplayTag::Guild_Human_OldCamp);
    default NotApplicableWhenOtherHasAnyOf.AddTag(GameplayTag::Guild_Human_OldCamp_FireMage); // already friends

    default RelationshipTowardsOther = ERelationship::Neutral;
    default HostilityTowardsOther = ERelationshipHostility::None;

    UFUNCTION(BlueprintOverride)
    bool IsApplicableFor(const AGothicCharacterState Me, const AGothicCharacterState Other) const
    {
        return G1R::UStoryG1R::Get().FireMagesDead == 1;
    }
}

// Gor Boba, Melvin and Gor Na Ran wait in the Sleeper Temple in the Sleeper guild (attack on sight), but their
// forced talks are meant to come first and start the fight themselves; they often attacked before talking.
// Neutral to the hero until he has heard their opening line. Weight 6 beats the guild rule (5) but not the
// talks' own enemy setting or the crime modifiers.
class UUPRelationship_TempleTalkersSpeakFirst : UPersonalRelationshipModifier
{
    default Weight = 6.0f;
    default bApplicableWhenOtherIsPlayer = true;
    default bApplicableWhenOtherIsNPC = false;

    default ApplicableWhenSelfHasAnyOf.AddTag(GameplayTag::Guild_SleeperTemple);

    default RelationshipTowardsOther = ERelationship::Neutral;
    default HostilityTowardsOther = ERelationshipHostility::None;

    UFUNCTION(BlueprintOverride)
    bool IsApplicableFor(const AGothicCharacterState Me, const AGothicCharacterState Other) const
    {
        if (!IsValid(Me) || !IsValid(Other))
            return false;
        // "Be gone! You're not welcome here."
        if (Me.CharacterUniqueName == n"ST_TPL_GorBoba_1455")
            return !Other.HasListenedTo(LocText("INFO_TPL_1455_GORBOBA_08_01"));
        // "And back he comes. Just as Master Kalom foretold."
        if (Me.CharacterUniqueName == n"SC_VLK_Melvin_582")
            return !Other.HasListenedTo(LocText("TEXT_WIP_CPWDQLC_20240827_220126_3286"));
        // "That's close enough." (his talk only exists in chapter 6)
        if (Me.CharacterUniqueName == n"SC_TPL_GorNaRan_1405")
            return G1R::UStoryG1R::Get() != nullptr && G1R::UStoryG1R::Get().IsInChapter(6)
                && !Other.HasListenedTo(LocText("INFO_TPL_1405_GORNARAN_INFO_13_01"));
        return false;
    }
}

// the eight whose death lets Syra, Velaya and Seraphia thank the hero (UChoiceSyra145457 and the other two)
bool UPAreWomensCaptorsDead()
{
    TArray<FName> captors;
    captors.Add(n"OC_EBR_Gomez_100");
    captors.Add(n"OC_EBR_Raven_105");
    captors.Add(n"OC_EBR_Scar_101");
    captors.Add(n"OC_EBR_Arto_102");
    captors.Add(n"OC_EBR_Bartholo_106");
    captors.Add(n"OC_GRD_Guard04_218");
    captors.Add(n"OC_GRD_Guard08_223");
    captors.Add(n"OC_GRD_Guard25_245");
    for (FName name : captors)
    {
        AGothicCharacterState captor = FCharacterUniqueName(name).CharacterState;
        if (!IsValid(captor) || !captor.IsEveryoneOfThisKindDead())
            return false;
    }
    return true;
}

// The women stop minding the hero in their rooms only once ESCAPEPLAN has started (the game's
// URS_Guild_Human_Crimes_OC_Castle_DisableTrespassing_Women), but their thanks need it not started, so they warned
// him off as a trespasser and refused to talk (cesarztemeri, Nexus 700 comment 182620365). The same rule, from the
// moment their captors are dead. A woman he hit himself stays angry for 21 game hours, as the game means it.
class UUPRelationship_SavedWomenAllowHero : UStaticRelationshipModifier
{
    default ForGuild.AddTag(GameplayTag::Guild_Human_OldCamp_WomanSlave);
    default Weight = 3.5f;

    UFUNCTION(BlueprintOverride)
    bool IsApplicableForWorld(UWorld ThisWorld) const
    {
        return UPAreWomensCaptorsDead();
    }

    default IgnoredCrimes.Add(FIgnoredCrimeSetup());
    default IgnoredCrimes.Last().AffectedLocations.AddTag(GameplayTag::Area_OldCamp);
    default IgnoredCrimes.Last().ByGuild.FindOrAdd(GameplayTag::Guild).AddTag(GameplayTag::Crime_Trespassing_OnGuild);
    default IgnoredCrimes.Last().ByGuild.FindOrAdd(GameplayTag::Guild).AddTag(GameplayTag::Crime_Trespassing_OnPerson);
}

#endif
