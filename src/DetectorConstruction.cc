#include "DetectorConstruction.hh"
#include "G4NistManager.hh"
#include "G4Box.hh"
#include "G4Sphere.hh"
#include "G4LogicalVolume.hh"
#include "G4PVPlacement.hh"
#include "G4SystemOfUnits.hh"
#include "G4RunManager.hh"

#include "G4VisAttributes.hh"
#include "G4Colour.hh"

DetectorConstruction::DetectorConstruction()
    : G4VUserDetectorConstruction(), fTargetLogic(nullptr), fMessenger(nullptr) {
    // Comando de macro para cambiar el material sin recompilar: /det/setMaterial G4_W
    fMessenger = new G4GenericMessenger(this, "/det/", "Control de geometria");
    fMessenger->DeclareMethod("setMaterial", &DetectorConstruction::SetTargetMaterial,
                              "Cambia el material del blanco (G4_W, G4_Mo, G4_Cu, G4_Al, G4_WATER)");
}

DetectorConstruction::~DetectorConstruction() {
    delete fMessenger;
}

G4VPhysicalVolume* DetectorConstruction::Construct() {
    G4NistManager* nist = G4NistManager::Instance();

    // Materiales
    G4Material* vacuum = nist->FindOrBuildMaterial("G4_Galactic");
    G4Material* defaultMat = nist->FindOrBuildMaterial("G4_W"); // Tungsteno por defecto

    // 1. Mundo (Vacío de 30x30x30 cm)
    G4Box* solidWorld = new G4Box("World", 15.0 * cm, 15.0 * cm, 15.0 * cm);
    G4LogicalVolume* logicWorld = new G4LogicalVolume(solidWorld, vacuum, "World");
    G4VPhysicalVolume* physWorld = new G4PVPlacement(0, G4ThreeVector(), logicWorld, "World", 0, false, 0);

    // 2. Blanco delgado: Lámina de 2x2 cm y 50 micrómetros de espesor (Z de -25 um a +25 um)
    G4Box* solidTarget = new G4Box("Target", 1.0 * cm, 1.0 * cm, 1.0 * um);
    fTargetLogic = new G4LogicalVolume(solidTarget, defaultMat, "Target");
    new G4PVPlacement(0, G4ThreeVector(0, 0, 0), fTargetLogic, "Target", logicWorld, false, 0);

    // 3. Sensor esférico envolvente (media esfera)
    G4Sphere* solidSensor = new G4Sphere("Sensor", 10.0 * cm, 10.1 * cm, 0. * deg, 360. * deg, 0. * deg, 90. * deg);
    G4LogicalVolume* logicSensor = new G4LogicalVolume(solidSensor, vacuum, "Sensor");

    // Atributos visuales: color azul cian translúcido (Alpha = 0.25)
    G4VisAttributes* visSensor = new G4VisAttributes(G4Colour(0.65, 0.95, 1.0, 0.70));
    visSensor->SetForceSolid(true);
    logicSensor->SetVisAttributes(visSensor);

    new G4PVPlacement(0, G4ThreeVector(0, 0, 0), logicSensor, "Sensor", logicWorld, false, 0);

    return physWorld;
}

void DetectorConstruction::SetTargetMaterial(G4String materialName) {
    G4Material* newMat = G4NistManager::Instance()->FindOrBuildMaterial(materialName);
    if (newMat && fTargetLogic) {
        fTargetLogic->SetMaterial(newMat);
        G4RunManager::GetRunManager()->PhysicsHasBeenModified();
        G4cout << ">>> Material del blanco cambiado a: " << materialName << G4endl;
    }
}