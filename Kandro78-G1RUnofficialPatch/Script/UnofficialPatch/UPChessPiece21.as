// Magnum Opus chess pieces: the 21 red and green pieces (blueprint Piece) are hidden; on BeginPlay each one
// unhides its StaticMesh when GetPlayerNicknameHashModuled() equals its ID. That function returns
// hash % 21 (0 to 20) while the IDs run 1 to 21, so piece 21 never shows and a name with remainder 0
// shows nothing. The patch shows piece 21 for exactly those names; every other player keeps their piece.

class UUPChessPiece21 : UGothicModExt_WorldSubsystem
{
    // piece 21, the red pawn in the cave room below the ruined tower by the sea
    const FVector PieceSpot = FVector(89708, -76506, -6202);
    // its map cell only loads near it; search for the actor only inside this range
    const float SearchRange = 15000;
    const float FindRange = 300;

    bool bTimerSet = false;
    AActor Piece;

    UFUNCTION(BlueprintOverride)
    void HandleReadyForPlay()
    {
        if (bTimerSet)
            return;
        bTimerSet = true;
        System::SetTimer(this, n"Check", 2.0, true);
    }

    UFUNCTION()
    void Check()
    {
        if (UPlayerHelper::GetPlayerNicknameHashModuled() != 0)
            return;
        APawn hero = Gameplay::GetPlayerPawn(0);
        if (hero == nullptr || hero.GetActorLocation().Distance(PieceSpot) > SearchRange)
            return;
        // a new actor comes with each cell load; the piece's own BeginPlay never hides it again
        if (Piece != nullptr && IsValid(Piece))
            return;
        Piece = FindPiece();
        if (Piece != nullptr)
            Show(Piece);
    }

    AActor FindPiece()
    {
        TArray<AActor> all;
        GetAllActorsOfClass(AActor, all);
        for (AActor a : all)
        {
            if (a.GetActorLocation().Distance(PieceSpot) < FindRange && a.GetName().ToString().StartsWith("Piece_C"))
                return a;
        }
        return nullptr;
    }

    void Show(AActor a)
    {
        for (UActorComponent c : a.GetComponentsByClass(UStaticMeshComponent::StaticClass()))
        {
            UStaticMeshComponent m = Cast<UStaticMeshComponent>(c);
            m.SetVisibility(true, false);
            m.SetHiddenInGame(false, false);
        }
    }
}
