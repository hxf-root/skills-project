#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "cJSON.h"
int main(void) {
    cJSON *item = cJSON_CreateObject();
    assert(item && cJSON_AddStringToObject(item, "message", "quote \" slash \\"));
    for (int format = 0; format != 2; ++format) {
        char *expected = format ? cJSON_Print(item) : cJSON_PrintUnformatted(item);
        char ok[256], small[5];
        assert(expected);
        memset(small, '!', sizeof small);
        assert(cJSON_PrintPreallocated(item, ok, sizeof ok, format));
        assert(strcmp(expected, ok) == 0);
        assert(!cJSON_PrintPreallocated(item, small, 4, format));
        assert(small[4] == '!');
        /* A failure is not transactional: a previously written prefix may remain. */
        char partial[17];
        memset(partial, '!', sizeof partial);
        assert(!cJSON_PrintPreallocated(item, partial, 16, format));
        assert(partial[0] == '{' && partial[16] == '!');
        cJSON_free(expected);
    }
    cJSON_Delete(item);
    puts("PASS: byte-for-byte parity for compact/formatted output; short buffer returns false; partial prefix possible; canaries unchanged");
    return 0;
}
