// G1R Unofficial Patch - Optional Tweaks: the part of the tweaks that running saves need.
// The tweaks themselves are the ScriptPatches (generated from tools/fixes.py TWEAKS).

#ifdef WITH_STORY_G1R

class UUPTweaksWorld : UGothicModExt_WorldSubsystem
{
    UFUNCTION(BlueprintOverride)
    void HandleReadyForPlay()
    {
        // gornabar-no-amulet only changes new games: take the amulet from a Gor Na Bar who still carries it
        AGothicCharacterState bar = FCharacterUniqueName(n"OM_TPL_GorNaBar_1400").CharacterState;
        if (bar != nullptr && bar.HasItem(UItAt_Amulet_Brotherhood, 1, 0))
            bar.RemoveItemFromInventory(UItAt_Amulet_Brotherhood, 1, 0);
        HideLeesMercenaryEnding();
        System::SetTimer(this, n"LeeTalksEarly", 2.0, true);
        System::SetTimer(this, n"MagesLetHeroSleep", 1.0, true);
    }

    // Lee's own ending of his Myxir task makes the hero a mercenary. For a Water Mage it counts as told, so
    // UUPTweaksTopic_LeeWaterMageReports ends the task. Needed on every load: the game's migration
    // LeeBadKnowledgeEntryForRankupMercenaryQuest forgets it again while the task is open.
    void HideLeesMercenaryEnding()
    {
        AGothicCharacterState hero = FCharacterUniqueName(n"Hero").CharacterState;
        if (hero != nullptr && hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_NewCamp_WaterMage) && G1R::Quest::NewCamp_NCCHAPTER3_RANKUPMERCENARY.IsRunning())
            hero.RememberTopic(G1R::Conversation::UChoiceLee114045);
    }

    // cesarztemeri (Nexus, 2026-12-13): the mages who share a room own every bed in it, and the game wakes a hero
    // whose bed belongs to someone asleep nearby. They give up the room while a Fire Mage hero lies in a bed. The one
    // whose own bed it is keeps it: he still wakes the hero, and without the room he would take him for an intruder.
    bool bRoomsGivenUp = false;

    UFUNCTION()
    void MagesLetHeroSleep()
    {
        AGothicCharacterState hero = FCharacterUniqueName(n"Hero").CharacterState;
        bool inBed = hero != nullptr && hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_OldCamp_FireMage) && hero.HasGameplayTag(GameplayTag::State_Interact_Sleep);
        if (inBed == bRoomsGivenUp)
            return;
        bRoomsGivenUp = inBed;
        TArray<FName> names;
        TArray<FName> beds;
        names.Add(n"OC_KDF_Corristo_402");
        beds.Add(n"IO_OC_BED_CORRISTO");
        names.Add(n"OC_KDF_Damarok_401");
        beds.Add(n"IO_OC_BED_DAMAROK");
        names.Add(n"OC_KDF_Drago_403");
        beds.Add(n"IO_OC_BED_DRAGO");
        names.Add(n"OC_KDF_Milten");
        beds.Add(n"IO_OC_BED_MILTEN");
        names.Add(n"OC_KDF_Rodriguez_400");
        beds.Add(n"IO_OC_BED_RODRIGUEZ");
        names.Add(n"OC_KDF_Torrez_405");
        beds.Add(n"IO_OC_BED_TORREZ");
        for (int i = 0; i < names.Num(); i++)
        {
            FInteractionSpotHandle bed(beds[i]);
            if (inBed && (bed.Transform.Location - hero.Character.GetActorLocation()).Size2D() < 100.0)
                continue;
            AGothicNPCState mage = FCharacterUniqueName(names[i]).NPCState;
            UGameplayAbility_CharacterAI_Gothic ai = IsValid(mage) ? Cast<UGameplayAbility_CharacterAI_Gothic>(mage.AI) : nullptr;
            UAIState_DailyRoutine routine = IsValid(ai) ? ai.GetDailyRoutineTemplate() : nullptr;
            if (!IsValid(routine) || mage.IsDead())
                continue;
            if (inBed)
                UOwnershipSubsystem::Get().RemovePersonalAreaOwnershipOfContext(mage, routine);
            else
                UOwnershipSubsystem::Get().SetPersonalAreaOwnershipForContext(mage, routine, routine.AreaOwnership);
        }
    }

    // cesarztemeri (Nexus, 2026-12-05): Lee's talk about his past waits on the bridge from the moment Saturas
    // sends the hero to Corristo, not from the Fire Mages' death. The game moves Lee to Saturas for their argument
    // first (routine Ncreport, then Start); once he is back on Start he goes to the bridge. Saturas' talk after
    // the massacre sends him to the bridge again, so a Lee who has already told his story goes home instead.
    UFUNCTION()
    void LeeTalksEarly()
    {
        AGothicCharacterState hero = FCharacterUniqueName(n"Hero").CharacterState;
        AGothicCharacterState lee = FCharacterUniqueName(n"NC_SLD_Lee_700").CharacterState;
        if (hero == nullptr || lee == nullptr || lee.IsDead() || G1R::UStoryG1R::Get().Saturas_BringFoci != 5)
            return;
        bool told = hero.HasListenedTo(LocText("SLD_700_LEE_DAMNPAST_INFO_08_02"));
        if (!told && lee.HasAssignedDailyRoutine(UDailyRoutine_NC_SLD_Lee_700_Start))
            lee.ExchangeDailyRoutineToClass(UDailyRoutine_NC_SLD_Lee_700_Damnpast);
        else if (told && lee.HasAssignedDailyRoutine(UDailyRoutine_NC_SLD_Lee_700_Damnpast))
            lee.ExchangeDailyRoutineToClass(UDailyRoutine_NC_SLD_Lee_700_Start);
    }
}

// Shifroval 142: after the Fire Mages' death the game makes the Old Camp angry at the hero, but some slip
// through. Bullit, Skip and Bartholo get a "neutral to everyone" role from their later routine, Orry and
// three guards have a guild without a location, which the game's rule needs. These seven stay angry.
// Weight 12 beats the neutral role (10) but not friends made in a talk or crimes (1000+).
// Left alone on purpose: Gomez (his own fight rule), Stone (he rewards the hero), Cohsel, the diggers.
class UUPTweaksRelationship_OldCampStaysAngry : UPersonalRelationshipModifier
{
    default Weight = 12.0f;
    default bApplicableWhenOtherIsPlayer = true;
    default bApplicableWhenOtherIsNPC = false;
    default ApplicableWhenSelfHasAllOf.AddTag(GameplayTag::Species_Human);
    default ApplicableWhenSelfHasAnyOf.AddTag(GameplayTag::Guild_Human_OldCamp);
    default RelationshipTowardsOther = ERelationship::Angry;

    TArray<FName> Names;
    default Names.Add(n"OCR_GRD_Bullit_203");
    default Names.Add(n"OCR_GRD_Skip_211");
    default Names.Add(n"OC_EBR_Bartholo_106");
    default Names.Add(n"OC_GRD_Orry_254");
    default Names.Add(n"OC_GRD_Guard30_281N");
    default Names.Add(n"OC_GRD_Guard30_282N");
    default Names.Add(n"OC_GRD_Guard40_292N");

    UFUNCTION(BlueprintOverride)
    bool IsApplicableFor(const AGothicCharacterState Me, const AGothicCharacterState Other) const
    {
        return G1R::UStoryG1R::Get().FireMagesDead == 1 && Names.Contains(Me.CharacterUniqueName);
    }
}

// cesarztemeri (Nexus, 2026-12-13): a mage may sleep in the beds of his own circle. The game waives only the
// guild's trespassing in the mages' rooms; each room also belongs to the mages who live in it, and that counted
// against a hero of the same guild too. Weight above the game's own rule for the rooms (30.5).
// Theft and lockpicking stay crimes.
class UUPTweaksRelationship_FireMagesShareRooms : UStaticRelationshipModifier
{
    default ForGuild.AddTag(GameplayTag::Guild_Human_OldCamp_FireMage);
    default Weight = 31.0f;
    default IgnoredCrimes.Add(FIgnoredCrimeSetup());
    default IgnoredCrimes.Last().AffectedLocations.AddTag(GameplayTag::Area_OldCamp_Castle_Room_FireMagesBuilding_Room);
    default IgnoredCrimes.Last().ByGuild.FindOrAdd(GameplayTag::Guild_Human_OldCamp_FireMage).AddTag(GameplayTag::Crime_Trespassing_OnPerson);
    default IgnoredCrimes.Last().ByGuild.FindOrAdd(GameplayTag::Guild_Human_OldCamp_FireMage).AddTag(GameplayTag::Crime_Interaction);
}

class UUPTweaksRelationship_WaterMagesShareRooms : UStaticRelationshipModifier
{
    default ForGuild.AddTag(GameplayTag::Guild_Human_NewCamp_WaterMage);
    default Weight = 31.0f;
    default IgnoredCrimes.Add(FIgnoredCrimeSetup());
    default IgnoredCrimes.Last().AffectedLocations.AddTag(GameplayTag::Area_NewCamp_Cave_WaterMages_Rooms);
    default IgnoredCrimes.Last().ByGuild.FindOrAdd(GameplayTag::Guild_Human_NewCamp_WaterMage).AddTag(GameplayTag::Crime_Trespassing_OnPerson);
    default IgnoredCrimes.Last().ByGuild.FindOrAdd(GameplayTag::Guild_Human_NewCamp_WaterMage).AddTag(GameplayTag::Crime_Interaction);
}

// Marker checked by UnofficialPatch's UP_SyraSparedByChoice (Conversation_NC_KDW_SATURAS_600.as):
// reassuring Seraphia about the Swamp Camp in chapter 3 spares Syra at Saturas' Fire Mage talk.
class UUPTweaks_SyraChoice : UObject {}

// cesarztemeri (Nexus, 2026-12-19): a Fire Mage the Old Camp threw out can ask Saturas to join the Circle of
// Water without becoming a mercenary first. A topic of its own here, since the patch already patches Saturas'
// file. It plays Saturas' join talk (UChoiceSaturas136787 minus "Lee took me in as a Mercenary") and his
// knowledge check (follow-up 137218); a hero who lacks alchemy or inscription comes back through the game's
// "I'm ready now" topic 136913. The oath has the game's own lines for a former Fire Mage.
// Taking it ends the mercenary route: A New Allegiance succeeds (its "I'm in" entry is left out) and Lee's
// task offer goes away, so Lee can't later make the new Water Mage a mercenary.
namespace G1R
{
    namespace Conversation
    {
        class UUPTweaksTopic_SaturasFireMageJoins : UTopic_Hero__NC_KDW_SATURAS_600
        {
            default DebugId = int64(0x5550000000000054);
            default Caption = LocText("INFO_NEFARIUS_WANNAMAGE_15_00");
            default PriorityRank = 3;

            default Rules.HideIfKnows(UUPTweaksTopic_SaturasFireMageJoins);

            UFUNCTION(BlueprintOverride)
            bool IsVisible() const
            {
                if (Hero == nullptr || !Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_OldCamp_FireMage))
                    return false;

                // Saturas has taken him in ("thrown out" topic) and Lee's route is still open
                if (Quest::NewCamp_NCCHAPTER4_BANNEDFROMOC == nullptr || !Quest::NewCamp_NCCHAPTER4_BANNEDFROMOC.IsRunning())
                    return false;

                // Lee's task already under way: that hero becomes a mercenary first, as in the game
                if (Quest::NewCamp_NCCHAPTER3_RANKUPMERCENARY != nullptr && Quest::NewCamp_NCCHAPTER3_RANKUPMERCENARY.HasBeenStarted())
                    return false;

                return G1R != nullptr && !G1R.HasReachedChapter(6);
            }

            UFUNCTION(BlueprintOverride)
            void Act()
            {
                // I'd like to become a Magician of the Circle of Water!
                Hero.AI.Say(LocText("INFO_NEFARIUS_WANNAMAGE_15_00"));
                // Ah. And why do you think you are ready to join the Circle of Water?
                Saturas.AI.Say(LocText("TEXT_WIP_KTDQKAE_20250110_175845"));
                GetCharacter(n"Hero").UnlockDocumentSegment(Document::UDocument_CH4_JOINWATERMAGES, Document::UDocumentSegment_CH4_JOINWATERMAGES_Start);
                Quest::NewCamp_NCCHAPTER3_JOINWATERMAGES.StartQuest();
                if (Hero.HasListenedTo(LocText("INFO_NEFARIUS_OCNEWS_04_05")))
                    Hero.AI.Say(LocText("KDW_600_SATURAS_HOGEAUFNAHME_15_00"));
                else
                    Hero.AI.Say(LocText("TEXT_WIP_KTDQKAE_20250110_175916"));
                // Very well. / But you understand I can't admit you just like that ...
                Saturas.AI.Say(LocText("TEXT_WIP_KTDQKAE_20250110_180030_2386"));
                Saturas.AI.Say(LocText("TEXT_WIP_KTDQKAE_20250110_180417"));

                if (Quest::NewCamp_NCCHAPTER4_BANNEDFROMOC_BANNEDFROMOC_OBJ_ASKLEE != nullptr && Quest::NewCamp_NCCHAPTER4_BANNEDFROMOC_BANNEDFROMOC_OBJ_ASKLEE.IsRunning())
                    Quest::NewCamp_NCCHAPTER4_BANNEDFROMOC_BANNEDFROMOC_OBJ_ASKLEE.SucceedQuest();
                Quest::NewCamp_NCCHAPTER4_BANNEDFROMOC.SucceedQuest();
                G1R.Lee_SldPossible = 0;

                // Saturas' knowledge check, as his follow-up 137218
                if (!Hero.HasLearnedSkill(UGE_Skill_Crafting_Alchemy))
                {
                    Saturas.AI.Say(LocText("TEXT_WIP_KTDQKAE_20250110_180824_3569"));
                    Saturas.AI.Say(LocText("TEXT_WIP_KTDQKAE_20250110_180945"));
                    GetCharacter(n"Hero").UnlockDocumentSegment(Document::UDocument_CH4_JOINWATERMAGES, Document::UDocumentSegment_CH4_JOINWATERMAGES_Alchemy);
                    Quest::NewCamp_NCCHAPTER3_JOINWATERMAGES_JOINWATERMAGES_OBJ_ALCHEMY.StartQuest();
                    EndConversation();
                    return;
                }
                Saturas.AI.Say(LocText("TEXT_WIP_KTDQKAE_20250110_180736"));
                Quest::NewCamp_NCCHAPTER3_JOINWATERMAGES_JOINWATERMAGES_OBJ_ALCHEMY.SucceedQuest();
                if (!Hero.HasLearnedSkill(UGE_Skill_Crafting_Inscription))
                {
                    Saturas.AI.Say(LocText("TEXT_WIP_KTDQKAE_20250110_181210_443"));
                    Saturas.AI.Say(LocText("TEXT_WIP_KTDQKAE_20250110_181350"));
                    GetCharacter(n"Hero").UnlockDocumentSegment(Document::UDocument_CH4_JOINWATERMAGES, Document::UDocumentSegment_CH4_JOINWATERMAGES_Inscription);
                    Quest::NewCamp_NCCHAPTER3_JOINWATERMAGES_JOINWATERMAGES_OBJ_INSCRIPTION.StartQuest();
                    EndConversation();
                    return;
                }
                Saturas.AI.Say(LocText("TEXT_WIP_KTDQKAE_20250110_181135_2801"));
                Saturas.AI.Say(LocText("TEXT_WIP_KTDQKAE_20250110_181155"));
                Saturas.AI.Say(LocText("TEXT_WIP_KTDQKAE_20250110_181447"));
                GetCharacter(n"Hero").UnlockDocumentSegment(Document::UDocument_CH4_JOINWATERMAGES, Document::UDocumentSegment_CH4_JOINWATERMAGES_Professions);
                Quest::NewCamp_NCCHAPTER3_JOINWATERMAGES_JOINWATERMAGES_OBJ_INSCRIPTION.SucceedQuest();
            }
        }

        // xdjoao (Nexus, 2026-12-29): a Water Mage who never did Lee's Myxir task (he joined through the topic above)
        // can still ask for it. Lee's explanation (UChoiceLee113706) without "you'll get your spot", and a report
        // without the armor and the guild. The journal's first and last entry stay out: they speak of joining the
        // mercenaries. Myxir's part is the game's own.
        class UUPTweaksTopic_LeeWaterMageTask : UTopic_Hero__NC_SLD_LEE_700
        {
            default DebugId = int64(0x5550000000000055);
            default Caption = LocText("TEXT_WIP_NWCJMDN_20241128_152708");
            default PriorityRank = 3;

            default Rules.HideIfKnows(UUPTweaksTopic_LeeWaterMageTask);

            UFUNCTION(BlueprintOverride)
            bool IsVisible() const
            {
                if (Hero == nullptr || !Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_NewCamp_WaterMage))
                    return false;
                if (Quest::NewCamp_NCCHAPTER3_RANKUPMERCENARY == nullptr || Quest::NewCamp_NCCHAPTER3_RANKUPMERCENARY.HasBeenStarted())
                    return false;
                // with Uriziel in play the Water Mages have other worries
                if (Quest::SleeperTemple_STCHAPTER5_URIZIEL != nullptr && Quest::SleeperTemple_STCHAPTER5_URIZIEL.HasBeenStarted())
                    return false;
                return Myxir != nullptr && !Myxir.IsDead();
            }

            UFUNCTION(BlueprintOverride)
            void Act()
            {
                // What do you need me to do?
                Hero.AI.Say(LocText("TEXT_WIP_NWCJMDN_20241128_152708"));
                // As you already know, we work for the Mages. One of them, Myxir, said he felt some kind of magic ...
                Lee.AI.Say(LocText("TEXT_WIP_NWCJMDN_20241128_141948"));
                Lee.AI.Say(LocText("TEXT_WIP_QMBPECM_20241204_144949"));
                Hero.AI.Say(LocText("TEXT_WIP_EIYYDND_20241129_151829"));
                Lee.AI.Say(LocText("TEXT_WIP_NWCJMDN_20241128_160340"));
                Lee.AI.Say(LocText("TEXT_WIP_VEUKWGL_20241205_222055"));
                Lee.AI.Say(LocText("TEXT_WIP_VEUKWGL_20241205_222235"));
                if (ensure(IsValid(Torlof))) { Torlof.ExchangeDailyRoutineToClass(UDailyRoutine_NC_SLD_Torlof_737_Start); }
                Myxir.ExchangeDailyRoutineToClass(UDailyRoutine_NC_KDW_Myxir_601_Wait);
                Myxir.TeleportToSpot(n"FP_SW_MYXIR_WAIT");
                Subdialog(
                    UTopic_Lee_113759,
                    UTopic_Lee_118178,
                    UUPTweaksTopic_LeeWaterMageAccepts
                );
            }
        }

        class UUPTweaksTopic_LeeWaterMageAccepts : UTopic_Hero__NC_SLD_LEE_700
        {
            default DebugId = int64(0x5550000000000056);
            default Caption = LocText("TEXT_WIP_NWCJMDN_20241128_155654_2801");
            default PriorityRank = 0;
            default bIsSubTopic = true;

            UFUNCTION(BlueprintOverride)
            void Act()
            {
                // All right. I'll handle it.
                Hero.AI.Say(LocText("TEXT_WIP_NWCJMDN_20241128_155654_2801"));
                GetCharacter(n"Hero").UnlockDocumentSegment(Document::UDocument_CH3_RANKUPMERCENARY, Document::UDocumentSegment_CH3_RANKUPMERCENARY_Location);
                Quest::NewCamp_NCCHAPTER3_RANKUPMERCENARY.StartQuest();
                Hero.RememberTopic(UChoiceLee114045); // see HideLeesMercenaryEnding
                EndConversation();
            }
        }

        class UUPTweaksTopic_LeeWaterMageReports : UTopic_Hero__NC_SLD_LEE_700
        {
            default DebugId = int64(0x5550000000000057);
            default Caption = FText::FromString("[Forced Conversation]");
            default PriorityRank = -1;

            default Rules.HideIfKnows(UUPTweaksTopic_LeeWaterMageReports);

            UFUNCTION(BlueprintOverride)
            bool IsVisible() const
            {
                return Hero != nullptr && Hero.IsTrulyPartOfGuild(GameplayTag::Guild_Human_NewCamp_WaterMage)
                    && Quest::NewCamp_NCCHAPTER3_RANKUPMERCENARY.IsRunning()
                    && Quest::NewCamp_NCCHAPTER3_RANKUPMERCENARY_RANKUPMERCENARY_OBJ_VIBRATIONS.HasSucceeded();
            }

            UFUNCTION(BlueprintOverride)
            void Act()
            {
                // Look who it is. / I helped Myxir find a book.
                Lee.AI.Say(LocText("TEXT_WIP_NWCJMDN_20241128_153505_686"));
                Hero.AI.Say(LocText("TEXT_WIP_NWCJMDN_20241128_153505"));
                if (G1R.Myxir_Quest_Completed.IsValid() && G1R.Myxir_Quest_Completed.IsAtLeastXMinutesAgo(60))
                    Lee.AI.Say(LocText("TEXT_WIP_QMBPECM_20241204_171254"));
                // He's very fond of that book. / Well, good work.
                Hero.AI.Say(LocText("TEXT_WIP_QMBPECM_20241204_171251"));
                Lee.AI.Say(LocText("TEXT_WIP_QMBPECM_20241204_171305"));
                Quest::NewCamp_NCCHAPTER3_RANKUPMERCENARY_RANKUPMERCENARY_OBJ_REPORT.SucceedQuest();
            }
        }
    }
}

#endif
