cmake_minimum_required(VERSION 3.20)
project(oplage_pytyliki_frameworks VERSION 1.0.0 LANGUAGES C)

add_library(oplage_pytyliki_frameworks SHARED src/oplage_frameworks.c src/reaper_provider.c)
target_include_directories(oplage_pytyliki_frameworks PUBLIC include)
set_target_properties(oplage_pytyliki_frameworks PROPERTIES
  C_STANDARD 11 C_STANDARD_REQUIRED YES C_EXTENSIONS NO
  WINDOWS_EXPORT_ALL_SYMBOLS ON)

if(MSVC)
  target_compile_options(oplage_pytyliki_frameworks PRIVATE /W4 /WX)
else()
  target_compile_options(oplage_pytyliki_frameworks PRIVATE -Wall -Wextra -Wpedantic -Werror)
endif()

enable_testing()
add_executable(oplage_pytyliki_tests tests/frameworks_test.c)
target_link_libraries(oplage_pytyliki_tests PRIVATE oplage_pytyliki_frameworks)
add_test(NAME oplage_pytyliki_tests COMMAND oplage_pytyliki_tests)

add_executable(oplage_reaper_provider_tests tests/reaper_provider_tests.c)
target_link_libraries(oplage_reaper_provider_tests PRIVATE oplage_pytyliki_frameworks)
if(MSVC)
  target_compile_options(oplage_reaper_provider_tests PRIVATE /W4 /WX)
else()
  target_compile_options(oplage_reaper_provider_tests PRIVATE -Wall -Wextra -Wpedantic -Werror)
endif()
add_test(NAME oplage-reaper-provider-abi-v1 COMMAND oplage_reaper_provider_tests)
