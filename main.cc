#include "G4RunManagerFactory.hh"
#include "G4UImanager.hh"
#include "G4VisExecutive.hh"
#include "G4UIExecutive.hh"
#include "FTFP_BERT.hh"
#include "G4EmStandardPhysics_option4.hh"

#include "DetectorConstruction.hh"
#include "ActionInitialization.hh"

int main(int argc, char** argv) {
    // 1. Crear el RunManager (soporta multihilo automáticamente)
    auto* runManager = G4RunManagerFactory::CreateRunManager(G4RunManagerType::Default);

    // 2. Inicializar Geometría
    runManager->SetUserInitialization(new DetectorConstruction());

    // 3. Inicializar Lista de Física Electromagnética de alta precisión (Option 4)
    G4VModularPhysicsList* physicsList = new FTFP_BERT();
    physicsList->ReplacePhysics(new G4EmStandardPhysics_option4());
    runManager->SetUserInitialization(physicsList);

    // 4. Inicializar Acciones (Generador, RunAction, SteppingAction)
    runManager->SetUserInitialization(new ActionInitialization());

    // 5. Configurar Interfaz de Usuario y Visualización
    G4UIExecutive* ui = nullptr;
    if (argc == 1) {
        ui = new G4UIExecutive(argc, argv);
    }

    G4VisManager* visManager = new G4VisExecutive();
    visManager->Initialize();

    G4UImanager* UImanager = G4UImanager::GetUIpointer();

    if (!ui) {
        // Modo Batch (sin gráficos, ideal para 500.000 eventos)
        G4String command = "/control/execute ";
        G4String fileName = argv[1];
        UImanager->ApplyCommand(command + fileName);
    } else {
        // Modo Interactivo con ventana 3D
        runManager->Initialize();
        UImanager->ApplyCommand("/vis/open OGL 600x600-0+0");
        UImanager->ApplyCommand("/vis/drawVolume");
        UImanager->ApplyCommand("/vis/viewer/set/viewpointVector 1 1 1");
        UImanager->ApplyCommand("/vis/scene/add/trajectories smooth");
        UImanager->ApplyCommand("/vis/scene/endOfEventAction accumulate");
        ui->SessionStart();
        delete ui;
    }

    delete visManager;
    delete runManager;

    return 0;
}