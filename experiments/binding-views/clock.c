#include <caml/mlvalues.h>
#include <time.h>

/* Linux, 64-bit OCaml. No allocation on the timed path. */
CAMLprim value monotonic_ns(value unit) {
  struct timespec ts;
  if (clock_gettime(CLOCK_MONOTONIC, &ts)) return Val_long(-1);
  return Val_long(ts.tv_sec * 1000000000L + ts.tv_nsec);
}
