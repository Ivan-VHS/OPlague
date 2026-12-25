add_library(oplage_combat_geometry STATIC
    src/combat_geometry.c
    include/oplague/combat_geometry.h
)
target_include_directories(oplage_combat_geometry PUBLIC include)
if(MSVC)
    target_compile_options(oplage_combat_geometry PRIVATE /W4 /sdl)
else()
    target_compile_options(oplage_combat_geometry PRIVATE -Wall -Wextra -Wpedantic -Wconversion -Wshadow)
endif()
if(BUILD_TESTING)
    add_executable(oplage_combat_geometry_tests tests/test_combat_geometry.c)
    target_link_libraries(oplage_combat_geometry_tests PRIVATE oplage_combat_geometry)
    add_test(NAME oplage_combat_geometry COMMAND oplage_combat_geometry_tests)
endif()
