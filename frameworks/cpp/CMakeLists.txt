cmake_minimum_required(VERSION 3.20)
project(oplage_frameworks_cpp VERSION 1.0.0 LANGUAGES CXX)

add_library(oplage_frameworks STATIC src/frameworks.cpp)
target_include_directories(oplage_frameworks PUBLIC include)
target_compile_features(oplage_frameworks PUBLIC cxx_std_20)
set_target_properties(oplage_frameworks PROPERTIES CXX_EXTENSIONS OFF)

if(MSVC)
  target_compile_options(oplage_frameworks PRIVATE /W4 /WX /permissive-)
else()
  target_compile_options(oplage_frameworks PRIVATE -Wall -Wextra -Wpedantic -Werror)
endif()

enable_testing()
add_executable(oplage_frameworks_tests tests/frameworks_test.cpp)
target_link_libraries(oplage_frameworks_tests PRIVATE oplage_frameworks)
add_test(NAME oplage_frameworks_tests COMMAND oplage_frameworks_tests)
