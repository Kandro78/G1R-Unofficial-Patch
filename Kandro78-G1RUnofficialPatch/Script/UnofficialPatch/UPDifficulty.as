// Made by Gothic 1 Remake\shared\make-difficulty-menu.py from shared\DifficultyMenu.as: change it there.
// Difficulty menu shared by the G1R Unofficial Patch and G1R Difficulty Menu. This is the template:
// shared\make-difficulty-menu.py writes it into both mods with their own class prefix (UP here), their
// mode (bAutoPrompt / bHotkey) and the texts (the TEXTS marker below). Edit it here, never in the mods.
// The game has no way to change the difficulty during a run. GetCurrentPreset (exe 0x145b7bd30, game 1.1)
// returns the first one set of: the game mode's DifficultyPresetOverride, the world settings' one, the
// profile's preset, the manager's own. SetCurrentPreset only sets the last, and only for registered presets
// (Standard and Custom), so it changes nothing in a running game; the game mode's override does (tested
// 2026-11-08: preset and all three groups switch at once). The game mode is made new with each load, so the
// choice is kept in a save slot both mods share and set again on every load.
// Patch mode (bAutoPrompt): a save whose profile lost its difficulty (Nexus report 2026-11-08, a save started
// on game 1.0.3) runs with none; the traders' chapter goods and restocks hang on the resources difficulty and
// stopped. The menu opens on such a load and asks once.
// Mod mode (bHotkey): F8 opens the menu at any time; "save's own difficulty" removes the override.
// Uninstalling both mods leaves the empty choice slots behind; nothing reads them then.

// the player's choice is kept as an empty save slot named after it (Kandro78-G1RDifficulty-Hard ...): both
// mods read it, while a slot's contents could only be read by the mod whose class wrote it
class UUPDifficultyChoice : USaveGame
{
}

namespace UPDifficulty
{
    const bool bAutoPrompt = true;
    const bool bHotkey = false;
    const FString Slot = "Kandro78-G1RDifficulty-";

    FString Language()
    {
        return Internationalization::GetCurrentLanguage().Left(2).ToLower();
    }

    // the texts that are not the game's own (the preset names and descriptions come from the game);
    // the translations are AI-written
    FString Text(FString Key)
    {
        FString code = Language();
        if (code == "de")
        {
            if (Key == "title") return "Schwierigkeitsgrad wählen";
            if (Key == "note") return "G1R Unofficial Patch: Dieser Spielstand hat seinen Schwierigkeitsgrad verloren, vermutlich durch ein Spielupdate. Ohne ihn füllen die Händler ihre Waren nicht mehr auf. Wähle den Schwierigkeitsgrad, auf dem du gespielt hast. Der Patch merkt sich deine Wahl. Die Händler füllen ihre Waren innerhalb weniger Spieltage wieder auf.";
            if (Key == "hint") return "[Hoch/Runter] Auswählen   [Enter] Bestätigen";
            if (Key == "title_mod") return "Schwierigkeitsgrad";
            if (Key == "note_mod") return "Ändert den Schwierigkeitsgrad des laufenden Spiels sofort und behält ihn für alle Spielstände, solange diese Mod installiert ist. Die Händler passen ihre Waren beim nächsten Auffüllen an. Wähle „Schwierigkeitsgrad des Spielstands“, um es wieder abzuschalten.";
            if (Key == "hint_mod") return "[Hoch/Runter] Auswählen   [Enter] Bestätigen   [F8] Schließen";
            if (Key == "own") return "Schwierigkeitsgrad des Spielstands";
            if (Key == "own_description") return "Keine Vorgabe: Das Spiel nutzt den Schwierigkeitsgrad, der für den Spielstand gespeichert ist.";
        }
        if (code == "fr")
        {
            if (Key == "title") return "Choisir une difficulté";
            if (Key == "note") return "G1R Unofficial Patch : cette sauvegarde a perdu son niveau de difficulté, probablement lors d'une mise à jour du jeu. Sans lui, les marchands ne renouvellent plus leurs marchandises. Choisissez la difficulté à laquelle vous jouiez. Le patch retient votre choix. Les marchands se réapprovisionnent en quelques jours de jeu.";
            if (Key == "hint") return "[Haut/Bas] Choisir   [Entrée] Confirmer";
            if (Key == "title_mod") return "Difficulté";
            if (Key == "note_mod") return "Change immédiatement la difficulté de la partie en cours et la conserve pour toutes vos sauvegardes tant que ce mod est installé. Les marchands adaptent leurs marchandises lors de leur prochain réapprovisionnement. Choisissez « Difficulté de la sauvegarde » pour le désactiver.";
            if (Key == "hint_mod") return "[Haut/Bas] Choisir   [Entrée] Confirmer   [F8] Fermer";
            if (Key == "own") return "Difficulté de la sauvegarde";
            if (Key == "own_description") return "Aucun réglage imposé : le jeu utilise la difficulté enregistrée pour cette sauvegarde.";
        }
        if (code == "it")
        {
            if (Key == "title") return "Scegli una difficoltà";
            if (Key == "note") return "G1R Unofficial Patch: questo salvataggio ha perso il livello di difficoltà, probabilmente con un aggiornamento del gioco. Senza di esso i mercanti non riforniscono più la merce. Scegli la difficoltà con cui stavi giocando. La patch ricorda la tua scelta. I mercanti si riforniscono entro pochi giorni di gioco.";
            if (Key == "hint") return "[Su/Giù] Seleziona   [Invio] Conferma";
            if (Key == "title_mod") return "Difficoltà";
            if (Key == "note_mod") return "Cambia subito la difficoltà della partita in corso e la mantiene per tutti i salvataggi finché questa mod è installata. I mercanti adeguano la merce al prossimo rifornimento. Scegli \"Difficoltà del salvataggio\" per disattivarla.";
            if (Key == "hint_mod") return "[Su/Giù] Seleziona   [Invio] Conferma   [F8] Chiudi";
            if (Key == "own") return "Difficoltà del salvataggio";
            if (Key == "own_description") return "Nessuna imposizione: il gioco usa la difficoltà salvata per questo salvataggio.";
        }
        if (code == "es")
        {
            if (Key == "title") return "Elige una dificultad";
            if (Key == "note") return "G1R Unofficial Patch: esta partida ha perdido su nivel de dificultad, probablemente por una actualización del juego. Sin él, los comerciantes dejan de reponer sus mercancías. Elige la dificultad con la que jugabas. El parche recuerda tu elección. Los comerciantes reponen sus mercancías en pocos días de juego.";
            if (Key == "hint") return "[Arriba/Abajo] Elegir   [Intro] Confirmar";
            if (Key == "title_mod") return "Dificultad";
            if (Key == "note_mod") return "Cambia al instante la dificultad de la partida en curso y la mantiene en todas tus partidas mientras este mod esté instalado. Los comerciantes ajustan sus mercancías en su próxima reposición. Elige «Dificultad de la partida» para desactivarlo.";
            if (Key == "hint_mod") return "[Arriba/Abajo] Elegir   [Intro] Confirmar   [F8] Cerrar";
            if (Key == "own") return "Dificultad de la partida";
            if (Key == "own_description") return "Sin imponer nada: el juego usa la dificultad guardada para esta partida.";
        }
        if (code == "pt")
        {
            if (Key == "title") return "Escolha uma dificuldade";
            if (Key == "note") return "G1R Unofficial Patch: este jogo salvo perdeu a dificuldade, provavelmente em uma atualização do jogo. Sem ela, os comerciantes param de repor suas mercadorias. Escolha a dificuldade em que você estava jogando. O patch lembra a sua escolha. Os comerciantes repõem as mercadorias em poucos dias de jogo.";
            if (Key == "hint") return "[Cima/Baixo] Escolher   [Enter] Confirmar";
            if (Key == "title_mod") return "Dificuldade";
            if (Key == "note_mod") return "Muda na hora a dificuldade do jogo em andamento e a mantém em todos os seus jogos salvos enquanto este mod estiver instalado. Os comerciantes ajustam as mercadorias na próxima reposição. Escolha \"Dificuldade do jogo salvo\" para desativar.";
            if (Key == "hint_mod") return "[Cima/Baixo] Escolher   [Enter] Confirmar   [F8] Fechar";
            if (Key == "own") return "Dificuldade do jogo salvo";
            if (Key == "own_description") return "Sem substituição: o jogo usa a dificuldade guardada para este jogo salvo.";
        }
        if (code == "pl")
        {
            if (Key == "title") return "Wybierz poziom trudności";
            if (Key == "note") return "G1R Unofficial Patch: ten zapis stracił poziom trudności, prawdopodobnie przez aktualizację gry. Bez niego handlarze przestają uzupełniać towary. Wybierz poziom trudności, na którym grałeś. Łatka zapamięta twój wybór. Handlarze uzupełnią towary w ciągu kilku dni w grze.";
            if (Key == "hint") return "[Góra/Dół] Wybierz   [Enter] Potwierdź";
            if (Key == "title_mod") return "Poziom trudności";
            if (Key == "note_mod") return "Od razu zmienia poziom trudności bieżącej gry i zachowuje go dla wszystkich zapisów, dopóki ten mod jest zainstalowany. Handlarze dostosują towary przy następnym uzupełnieniu. Wybierz „Poziom trudności zapisu”, aby to wyłączyć.";
            if (Key == "hint_mod") return "[Góra/Dół] Wybierz   [Enter] Potwierdź   [F8] Zamknij";
            if (Key == "own") return "Poziom trudności zapisu";
            if (Key == "own_description") return "Bez zmian: gra używa poziomu trudności zapisanego dla tego zapisu.";
        }
        if (code == "ru")
        {
            if (Key == "title") return "Выберите сложность";
            if (Key == "note") return "G1R Unofficial Patch: в этом сохранении пропал уровень сложности, вероятно, из-за обновления игры. Без него торговцы перестают пополнять товары. Выберите сложность, на которой вы играли. Патч запомнит ваш выбор. Торговцы пополнят товары в течение нескольких игровых дней.";
            if (Key == "hint") return "[Вверх/Вниз] Выбрать   [Enter] Подтвердить";
            if (Key == "title_mod") return "Сложность";
            if (Key == "note_mod") return "Сразу меняет сложность текущей игры и сохраняет её для всех ваших сохранений, пока установлен этот мод. Торговцы обновят товары при следующем пополнении. Выберите «Сложность сохранения», чтобы отключить.";
            if (Key == "hint_mod") return "[Вверх/Вниз] Выбрать   [Enter] Подтвердить   [F8] Закрыть";
            if (Key == "own") return "Сложность сохранения";
            if (Key == "own_description") return "Без замены: игра использует сложность, сохранённую для этого сохранения.";
        }
        if (code == "zh")
        {
            if (Key == "title") return "选择难度";
            if (Key == "note") return "G1R Unofficial Patch：此存档丢失了难度设置，可能是游戏更新导致的。没有难度设置，商人将不再补货。请选择你之前游玩的难度。补丁会记住你的选择。商人会在几个游戏日内补货。";
            if (Key == "hint") return "[上/下] 选择   [Enter] 确认";
            if (Key == "title_mod") return "难度";
            if (Key == "note_mod") return "立即更改当前游戏的难度，并在安装此模组期间对你的所有存档保持该难度。商人会在下次补货时调整商品。选择“存档自身的难度”即可关闭。";
            if (Key == "hint_mod") return "[上/下] 选择   [Enter] 确认   [F8] 关闭";
            if (Key == "own") return "存档自身的难度";
            if (Key == "own_description") return "不覆盖：游戏使用此存档保存的难度。";
        }
        if (code == "ja")
        {
            if (Key == "title") return "難易度を選択";
            if (Key == "note") return "G1R Unofficial Patch：このセーブデータは難易度設定を失っています（ゲームのアップデートが原因と思われます）。難易度がないと商人は商品を補充しません。プレイしていた難易度を選んでください。パッチはこの選択を記憶します。商人は数日（ゲーム内時間）で商品を補充します。";
            if (Key == "hint") return "[上/下] 選択   [Enter] 決定";
            if (Key == "title_mod") return "難易度";
            if (Key == "note_mod") return "プレイ中のゲームの難易度をすぐに変更し、このMODが導入されている間はすべてのセーブに適用します。商人は次の補充時に商品を調整します。「セーブデータの難易度」を選ぶと解除されます。";
            if (Key == "hint_mod") return "[上/下] 選択   [Enter] 決定   [F8] 閉じる";
            if (Key == "own") return "セーブデータの難易度";
            if (Key == "own_description") return "上書きしません：このセーブに保存された難易度を使います。";
        }
        if (Key == "title") return "Choose a difficulty";
        if (Key == "note") return "G1R Unofficial Patch: this save has lost its difficulty setting, probably in a game update. Without it, traders stop restocking their goods. Pick the difficulty you were playing on. The patch remembers your choice. Traders restock within a few in-game days.";
        if (Key == "hint") return "[Up/Down] Select   [Enter] Confirm";
        if (Key == "title_mod") return "Difficulty";
        if (Key == "note_mod") return "Changes the difficulty of the running game at once and keeps it for all your saves while this mod is installed. Traders adjust their goods at their next restock. Choose \"Save's own difficulty\" to switch it off.";
        if (Key == "hint_mod") return "[Up/Down] Select   [Enter] Confirm   [F8] Close";
        if (Key == "own") return "Save's own difficulty";
        if (Key == "own_description") return "No override: the game uses the difficulty stored for this save.";
        return Key;
    }

    bool WideScript()
    {
        return Language() == "zh" || Language() == "ja";
    }

    FLinearColor Srgb(float R, float G, float B, float A = 1.0)
    {
        return FLinearColor(Linear(R), Linear(G), Linear(B), A);
    }

    float Linear(float C)
    {
        float c = C / 255.0;
        return c <= 0.04045 ? c / 12.92 : Math::Pow((c + 0.055) / 1.055, 2.4);
    }
}

// the menu panel, painted like the Cheat Menu's (the game's tooltip backdrop, fonts and title ornament)
class UUPDifficultyWidget : UUserWidget
{
    UPROPERTY()
    UFont BodyFont;
    UPROPERTY()
    UFont TitleFont;
    UPROPERTY()
    USlateBrushAsset Backdrop;
    UPROPERTY()
    USlateBrushAsset TitleLine;

    FString Title;
    FString Note;
    FString Hint;
    TArray<FString> Names;
    TArray<FString> Descriptions;
    int Selected = 1;
    FVector2D Screen = FVector2D(1920, 1080); // the viewport in slate units

    const float Width = 700;
    const float Pad = 28;
    const float RowH = 34;

    void Load()
    {
        BodyFont = FAssetPreload::BlockingLoad(TSoftObjectPtr<UFont>(n"/Game/UI/Fonts/NotoSerif-Regular_Font.NotoSerif-Regular_Font"));
        TitleFont = FAssetPreload::BlockingLoad(TSoftObjectPtr<UFont>(n"/Game/UI/Fonts/Boucherie-Block_Font.Boucherie-Block_Font"));
        Backdrop = Brush(n"/Game/UI/Textures/Common/T_GrungeTooltipBackground_Wide.T_GrungeTooltipBackground_Wide");
        TitleLine = Brush(n"/Game/UI/Textures/ManagementUI/Inventory/T_TooltipTitleLine.T_TooltipTitleLine");
    }

    // nullptr when a game update moved the texture: a flat backdrop and a plain line are drawn then
    USlateBrushAsset Brush(FName AssetPath)
    {
        UTexture2D texture = FAssetPreload::BlockingLoad(TSoftObjectPtr<UTexture2D>(AssetPath));
        if (texture == nullptr)
            return nullptr;
        USlateBrushAsset brush = Cast<USlateBrushAsset>(NewObject(this, USlateBrushAsset));
        brush.Brush = Widget::MakeBrushFromTexture(texture);
        return brush;
    }

    // a widget cannot measure text while painting, so the width is estimated
    float TextWidth(FString S, float Size) const
    {
        return S.Len() * Size * (UPDifficulty::WideScript() ? 1.0 : 0.74); // measured on a 1440p screenshot of the German note (2026-11-08)
    }

    // lines that fit Limit: at spaces, or anywhere for Chinese and Japanese (no spaces between words)
    TArray<FString> Wrap(FString S, float Size, float Limit) const
    {
        TArray<FString> lines;
        if (UPDifficulty::WideScript())
        {
            int per = Math::Max(1, Math::FloorToInt(Limit / Size));
            for (int i = 0; i < S.Len(); i += per)
                lines.Add(S.Mid(i, per));
            return lines;
        }
        TArray<FString> words;
        S.ParseIntoArray(words, " ", true);
        FString line = "";
        for (FString word : words)
        {
            FString longer = line == "" ? word : line + " " + word;
            if (line != "" && TextWidth(longer, Size) > Limit)
            {
                lines.Add(line);
                line = word;
            }
            else
                line = longer;
        }
        if (line != "")
            lines.Add(line);
        return lines;
    }

    void Fill(FPaintContext& Context, float L, float T, float W, float H, FLinearColor Color) const
    {
        float scale = WidgetLayout::GetViewportScale();
        Widget::DrawLine(Context, FVector2D(L, T + H * 0.5), FVector2D(L + W, T + H * 0.5), Color, false, H * Math::Max(scale, 1.0));
    }

    void Text(FPaintContext& Context, FString S, float L, float T, UFont Font, float Size, FLinearColor Color) const
    {
        Widget::DrawTextFormatted(Context, FText::FromString(S), FVector2D(L, T), Font, Size, NAME_None, Color);
    }

    UFUNCTION(BlueprintOverride)
    void OnPaint(FPaintContext& Context) const
    {
        const FLinearColor titleColor = UPDifficulty::Srgb(243, 214, 203);
        const FLinearColor textColor = UPDifficulty::Srgb(244, 226, 217);
        const FLinearColor muted = UPDifficulty::Srgb(170, 165, 160);
        const FLinearColor hairline = UPDifficulty::Srgb(87, 87, 87);
        const FLinearColor plate = UPDifficulty::Srgb(250, 223, 207);
        const FLinearColor plateText = UPDifficulty::Srgb(14, 12, 11);
        const float inner = Width - 2 * Pad;

        TArray<FString> note = Wrap(Note, 15, inner);
        TArray<FString> description = Wrap(Selected < Descriptions.Num() ? Descriptions[Selected] : "", 14, inner);
        const float height = Pad + 44 + 30 + note.Num() * 22 + 16 + Names.Num() * RowH + 14 + 3 * 20 + 14 + 22 + Pad * 0.5;
        const float left = (Screen.X - Width) * 0.5;
        float y = Math::Max(20.0, (Screen.Y - height) * 0.5);

        if (Backdrop != nullptr)
            Widget::DrawBox(Context, FVector2D(left, y), FVector2D(Width, height), Backdrop, UPDifficulty::Srgb(255, 255, 255, 0.97));
        else
            Fill(Context, left, y, Width, height, UPDifficulty::Srgb(10, 10, 10, 0.94));

        y += Pad;
        Text(Context, Title, left + (Width - TextWidth(Title, 23.5)) * 0.5, y, TitleFont, 30, titleColor); // the block title font runs narrower
        y += 44;
        if (TitleLine != nullptr)
            Widget::DrawBox(Context, FVector2D(left + Width * 0.5 - 150, y), FVector2D(300, 24), TitleLine, titleColor);
        y += 30;

        for (FString line : note)
        {
            Text(Context, line, left + Pad, y, BodyFont, 15, textColor);
            y += 22;
        }
        y += 16;

        for (int i = 0; i < Names.Num(); i++)
        {
            if (i == Selected)
                Fill(Context, left + Pad - 10, y, inner + 20, RowH, plate);
            Text(Context, Names[i], left + Pad, y + 5, BodyFont, 17, i == Selected ? plateText : textColor);
            y += RowH;
        }
        y += 14;
        for (int i = 0; i < 3; i++) // room for three lines, so the panel keeps its size while selecting
        {
            if (i < description.Num())
                Text(Context, description[i], left + Pad, y, BodyFont, 14, muted);
            y += 20;
        }
        y += 6;
        Fill(Context, left + Pad, y, inner, 1, hairline);
        Text(Context, Hint, left + Pad, y + 8, BodyFont, 12, muted);
    }
}

class UUPDifficultyMenu : UGothicModExt_WorldSubsystem
{
    UPROPERTY()
    UUPDifficultyWidget Panel;
    UPROPERTY()
    TArray<TSubclassOf<UDifficultyPreset>> Presets; // a null entry: the save's own difficulty (mod mode)
    UPROPERTY()
    APawn Bound; // the character the keys are bound on (none: bind again)
    float64 LastKeyTime = -1;

    UFUNCTION(BlueprintOverride)
    void HandleReadyForPlay()
    {
        CheckPreset();
        // riding a scavenger moves player input to the mount and back: bind the keys again when it changes
        System::SetTimer(this, n"OnTick", 0.5, true);
    }

    UFUNCTION()
    void OnTick()
    {
        if (UPDifficulty::bHotkey || IsOpen())
            BindKeys(Gameplay::GetPlayerCharacter(0));
    }

    // The remembered choice goes on again. Mod mode: for every save, that is the mod's job. Patch mode: only for
    // a save that has lost its difficulty, so a healthy save (a new game on Hard, say) keeps its own; a save
    // that still has none and no remembered choice gets the menu.
    void CheckPreset()
    {
        UDifficultyManagerSubsystem manager = UDifficultyManagerSubsystem::Get();
        bool lost = !manager.GetCurrentPreset().IsValid() || !manager.GetResourcesDifficultySettingsClass().IsValid();
        TSubclassOf<UDifficultyPreset> kept = Remembered();
        if (kept.IsValid() && (UPDifficulty::bHotkey || lost) && Apply(kept))
            return;
        if (UPDifficulty::bAutoPrompt && lost)
            Open();
    }

    // the presets a choice can name, with their slot names
    TArray<TSubclassOf<UDifficultyPreset>> Choosable()
    {
        TArray<TSubclassOf<UDifficultyPreset>> presets;
        presets.Add(UDifficultyPreset_Easy::StaticClass());
        presets.Add(UDifficultyPreset_Standard::StaticClass());
        presets.Add(UDifficultyPreset_Hard::StaticClass());
        return presets;
    }

    FString SlotOf(TSubclassOf<UDifficultyPreset> Preset)
    {
        return UPDifficulty::Slot + Preset.Get().GetName().ToString().Replace("DifficultyPreset_", "");
    }

    TSubclassOf<UDifficultyPreset> Remembered()
    {
        for (TSubclassOf<UDifficultyPreset> preset : Choosable())
        {
            if (Gameplay::DoesSaveGameExist(SlotOf(preset), 0))
                return preset;
        }
        return TSubclassOf<UDifficultyPreset>();
    }

    bool Apply(TSubclassOf<UDifficultyPreset> Preset)
    {
        AGothicGameMode mode = Cast<AGothicGameMode>(Gameplay::GetGameMode());
        if (mode == nullptr)
            return false;
        mode.DifficultyPresetOverride = Preset;
        return true;
    }

    bool IsOpen()
    {
        return Panel != nullptr && Panel.IsInViewport();
    }

    void Open()
    {
        if (IsOpen())
            return;
        APlayerController controller = Gameplay::GetPlayerController(0);
        if (controller == nullptr || Gameplay::GetPlayerCharacter(0) == nullptr)
            return;
        Panel = Cast<UUPDifficultyWidget>(WidgetBlueprint::CreateWidget(UUPDifficultyWidget, controller));
        if (Panel == nullptr)
            return;
        Panel.Load();
        Panel.Title = UPDifficulty::Text(UPDifficulty::bHotkey ? "title_mod" : "title");
        Panel.Note = UPDifficulty::Text(UPDifficulty::bHotkey ? "note_mod" : "note");
        Panel.Hint = UPDifficulty::Text(UPDifficulty::bHotkey ? "hint_mod" : "hint");
        // the game's own presets (Custom needs the game's settings page, so it is left out); the game's
        // GetDifficultyPresetArray lists only Standard and Custom (seen 2026-11-08)
        Presets = Choosable();
        for (TSubclassOf<UDifficultyPreset> preset : Presets)
        {
            UDifficultyPreset d = Cast<UDifficultyPreset>(preset.Get().GetDefaultObject());
            Panel.Names.Add(d.GetPresetName().ToString());
            Panel.Descriptions.Add(d.GetPresetDescription().ToString());
        }
        if (UPDifficulty::bHotkey)
        {
            Presets.Add(TSubclassOf<UDifficultyPreset>());
            Panel.Names.Add(UPDifficulty::Text("own"));
            Panel.Descriptions.Add(UPDifficulty::Text("own_description"));
        }
        // start on the difficulty in use: the override if there is one, else the game's
        TSubclassOf<UDifficultyPreset> current = Remembered();
        bool overridden = current.IsValid();
        if (!overridden)
            current = UDifficultyManagerSubsystem::Get().GetCurrentPreset();
        Panel.Selected = 1;
        for (int i = 0; i < Presets.Num(); i++)
        {
            if (Presets[i].IsValid() && Presets[i] == current)
                Panel.Selected = i;
        }
        if (UPDifficulty::bHotkey && !overridden)
            Panel.Selected = Presets.Num() - 1;
        int x = 0;
        int y = 0;
        controller.GetViewportSize(x, y);
        float scale = Math::Max(WidgetLayout::GetViewportScale(), 0.1);
        Panel.Screen = FVector2D(x / scale, y / scale);
        Panel.AddToViewport(2000);
        Panel.SetVisibility(ESlateVisibility::HitTestInvisible);
        BindKeys(Gameplay::GetPlayerCharacter(0));
    }

    void Close()
    {
        if (Panel != nullptr)
            Panel.RemoveFromParent();
        Panel = nullptr;
    }

    // a character that is let go and taken over again gets its input component rebuilt in place: it
    // still compares equal, but the keys on it are gone
    UFUNCTION()
    void OnControllerChanged(APawn Pawn, AController OldController, AController NewController)
    {
        Bound = nullptr;
    }

    void BindKeys(APawn Character)
    {
        if (Character == nullptr || Character == Bound)
            return;
        UInputComponent input = UInputComponent::Get(Character);
        if (input == nullptr)
            return; // not ready yet, the timer tries again
        Bound = Character;
        Character.ReceiveControllerChangedDelegate.AddUFunction(this, n"OnControllerChanged");
        FInputActionHandlerDynamicSignature onKey = FInputActionHandlerDynamicSignature(this, n"OnKey");
        TArray<FKey> keys;
        keys.Add(EKeys::Up);
        keys.Add(EKeys::Down);
        keys.Add(EKeys::Enter);
        keys.Add(EKeys::NumPadEight);
        keys.Add(EKeys::NumPadTwo);
        keys.Add(EKeys::NumPadFive);
        if (UPDifficulty::bHotkey)
        {
            keys.Add(EKeys::F8);
            keys.Add(EKeys::BackSpace);
        }
        for (FKey key : keys)
            input.BindKey(key, EInputEvent::IE_Pressed, onKey, false);
    }

    UFUNCTION()
    void OnKey(FKey Key)
    {
        // a key bound twice on the same input arrives twice per frame
        float64 now = Gameplay::GetRealTimeSeconds();
        if (now == LastKeyTime)
            return;
        LastKeyTime = now;
        if (Key == EKeys::F8)
        {
            if (IsOpen())
                Close();
            else
                Open();
            return;
        }
        if (!IsOpen())
            return;
        if (Key == EKeys::BackSpace)
            Close();
        else if (Key == EKeys::Up || Key == EKeys::NumPadEight)
            Panel.Selected = (Panel.Selected + Presets.Num() - 1) % Presets.Num();
        else if (Key == EKeys::Down || Key == EKeys::NumPadTwo)
            Panel.Selected = (Panel.Selected + 1) % Presets.Num();
        else
        {
            Choose(Presets[Panel.Selected]);
            return;
        }
        if (IsOpen())
            Panel.InvalidateLayoutAndVolatility();
    }

    // an empty Preset (mod mode): no override, the game's own difficulty again
    void Choose(TSubclassOf<UDifficultyPreset> Preset)
    {
        if (!Apply(Preset))
            return; // no game mode: the menu stays
        for (TSubclassOf<UDifficultyPreset> preset : Choosable())
        {
            if (preset != Preset && Gameplay::DoesSaveGameExist(SlotOf(preset), 0))
                Gameplay::DeleteGameInSlot(SlotOf(preset), 0);
        }
        if (Preset.IsValid())
            Gameplay::SaveGameToSlot(Gameplay::CreateSaveGameObject(UUPDifficultyChoice::StaticClass()), SlotOf(Preset), 0);
        Close();
    }
}
