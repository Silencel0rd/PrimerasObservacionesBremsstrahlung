#include "SteppingAction.hh"
#include "G4Step.hh"
#include "G4Track.hh"
#include "G4Gamma.hh"
#include "G4VProcess.hh"
#include "G4RunManager.hh"
#include "G4AnalysisManager.hh"
#include "G4SystemOfUnits.hh"
#include <cmath>

SteppingAction::SteppingAction() : G4UserSteppingAction() {}
SteppingAction::~SteppingAction() {}

void SteppingAction::UserSteppingAction(const G4Step* step) {
    G4Track* track = step->GetTrack();

    // 1. Filtrar solo fotones (gamma)
    if (track->GetDefinition() != G4Gamma::Definition()) return;

    // 2. Detectar el instante exacto en que entra al volumen "Sensor"
    G4StepPoint* prePoint = step->GetPreStepPoint();
    if (prePoint->GetStepStatus() != fGeomBoundary) return;

    G4VPhysicalVolume* volume = prePoint->GetTouchableHandle()->GetVolume();
    if (!volume || volume->GetName() != "Sensor") return;

    // 3. Extraer energía, ángulo respecto al eje +Z y proceso creador
    G4double energy_keV = prePoint->GetKineticEnergy() / keV;
    G4ThreeVector dir = prePoint->GetMomentumDirection();
    G4double theta_deg = std::acos(dir.z()) / deg;

    G4String creatorProcess = "Primario";
    if (track->GetCreatorProcess()) {
        creatorProcess = track->GetCreatorProcess()->GetProcessName();
    }

    G4int eventID = G4RunManager::GetRunManager()->GetCurrentEvent()->GetEventID();

    // 4. Guardar fila en el CSV
    auto analysisManager = G4AnalysisManager::Instance();
    analysisManager->FillNtupleIColumn(0, eventID);
    analysisManager->FillNtupleDColumn(1, energy_keV);
    analysisManager->FillNtupleDColumn(2, theta_deg);
    analysisManager->FillNtupleSColumn(3, creatorProcess);
    analysisManager->AddNtupleRow();

    // Detener el fotón una vez medido para no contarlo dos veces si rebota
    track->SetTrackStatus(fStopAndKill);
}