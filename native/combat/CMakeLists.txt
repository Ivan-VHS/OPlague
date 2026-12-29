add_library(oplague_combat_geometry STATIC
    src/combat_geometry.c
    include/oplague/combat_geometry.h
)
target_include_directories(oplague_combat_geometry PUBLIC include)
if(MSVC)
    target_compile_options(oplague_combat_geometry PRIVATE /W4 /sdl)
else()
    target_compile_options(oplague_combat_geometry PRIVATE -Wall -Wextra -Wpedantic -Wconversion -Wshadow)
endif()
if(BUILD_TESTING)
    add_executable(oplague_combat_geometry_tests tests/test_combat_geometry.c)
    target_link_libraries(oplague_combat_geometry_tests PRIVATE oplague_combat_geometry)
    add_test(NAME oplague_combat_geometry COMMAND oplague_combat_geometry_tests)
endif()
