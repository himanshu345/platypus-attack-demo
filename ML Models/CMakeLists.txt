cmake_minimum_required(VERSION 3.10)
project(energy_measurement)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Find LibTorch
find_package(Torch REQUIRED)

# Add your source files
add_executable(main
    ${CMAKE_CURRENT_SOURCE_DIR}/main.cpp
    ${CMAKE_CURRENT_SOURCE_DIR}/../measure/measure.cpp
)


# Link LibTorch
target_link_libraries(main "${TORCH_LIBRARIES}")

# Allow large rpath for LibTorch
set_property(TARGET main PROPERTY CXX_STANDARD 17)
set_property(TARGET main PROPERTY RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}")

# Remove -Wdeprecated-copy warnings (optional)
add_compile_options(-Wno-deprecated-copy)

