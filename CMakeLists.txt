cmake_minimum_required(VERSION 3.16...3.27)
project(EstudioBremsstrahlung)

find_package(Geant4 REQUIRED ui_all vis_all)
include(${Geant4_USE_FILE})

include_directories(${PROJECT_SOURCE_DIR}/include)

file(GLOB sources ${PROJECT_SOURCE_DIR}/src/*.cc)
file(GLOB headers ${PROJECT_SOURCE_DIR}/include/*.hh)

add_executable(EstudioBremsstrahlung main.cc ${sources} ${headers})
target_link_libraries(EstudioBremsstrahlung ${Geant4_LIBRARIES})

# Copiar automáticamente la macro a la carpeta de compilación
configure_file(estudio_Z.mac ${PROJECT_BINARY_DIR}/estudio_Z.mac COPYONLY)