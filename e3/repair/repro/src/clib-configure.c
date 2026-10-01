#include <stdio.h>

#include "common/clib-settings.h"

int main(int argc, char **argv) {
  (void)argc;
  (void)argv;
  printf("clib-configure %s\n", clib_settings_version());
  return 0;
}
