#include "RunAction.hh"
#include "G4AnalysisManager.hh"
#include "G4Run.hh"

RunAction::RunAction() : G4UserRunAction() {
    auto analysisManager = G4AnalysisManager::Instance();
    analysisManager->SetDefaultFileType("csv");
    analysisManager->SetVerboseLevel(1);

    // Creamos la tabla (N-tupla) con las 4 columnas de estudio
    analysisManager->CreateNtuple("Fotones", "Espectro y angulo de Bremsstrahlung");
    analysisManager->CreateNtupleIColumn("EventID");
    analysisManager->CreateNtupleDColumn("Energia_keV");
    analysisManager->CreateNtupleDColumn("Theta_deg");
    analysisManager->CreateNtupleSColumn("Proceso");
    analysisManager->FinishNtuple();
}

RunAction::~RunAction() {}

void RunAction::BeginOfRunAction(const G4Run* run) {
    auto analysisManager = G4AnalysisManager::Instance();
    // Nombre de archivo distinto por cada Run (Run0, Run1, etc.)
    G4String fileName = "bremsstrahlung_run" + std::to_string(run->GetRunID());
    analysisManager->OpenFile(fileName);
}

void RunAction::EndOfRunAction(const G4Run* run) {
    auto analysisManager = G4AnalysisManager::Instance();
    analysisManager->Write();
    analysisManager->CloseFile();
}