#include "PrimaryGeneratorAction.hh"
#include "G4ParticleTable.hh"
#include "G4ParticleDefinition.hh"
#include "G4SystemOfUnits.hh"
#include "Randomize.hh" // Necesario para G4UniformRand()
#include <cmath>        // Necesario para sqrt, cos y sin

PrimaryGeneratorAction::PrimaryGeneratorAction() : G4VUserPrimaryGeneratorAction() {
    fParticleGun = new G4ParticleGun(1);

    G4ParticleTable* particleTable = G4ParticleTable::GetParticleTable();
    G4ParticleDefinition* particle = particleTable->FindParticle("e-");

    fParticleGun->SetParticleDefinition(particle);
    fParticleGun->SetParticleEnergy(30.0 * keV);
    fParticleGun->SetParticleMomentumDirection(G4ThreeVector(0.0, 0.0, 1.0));
}

PrimaryGeneratorAction::~PrimaryGeneratorAction() {
    delete fParticleGun;
}

void PrimaryGeneratorAction::GeneratePrimaries(G4Event* anEvent) {
    // 1. Definimos el radio del haz (2 mm = diámetro de 4 mm)
    G4double radioMax = 2.0 * mm;

    // 2. Sorteamos coordenadas aleatorias uniformes dentro de un círculo
    G4double r = radioMax * std::sqrt(G4UniformRand());
    G4double phi = 2.0 * 3.14159265359 * G4UniformRand();

    G4double x0 = r * std::cos(phi);
    G4double y0 = r * std::sin(phi);

    // 3. Asignamos la nueva posición antes de disparar cada electrón
    fParticleGun->SetParticlePosition(G4ThreeVector(x0, y0, -12.0 * cm));
    fParticleGun->GeneratePrimaryVertex(anEvent);
}