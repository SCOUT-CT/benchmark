#include "utils.h"

#define MAX_NB_BITS 32

uint32_t str_to_u32_nonct(const char *str)
{
    uint32_t result = 0;
    while (*str)
    {
        char c = *str;
        if (c >= '0' && c <= '9')
        {
            result = result * 10 + (c - '0');
        }
        else
        {
            break;
        }
        str++;
    }
    return result;
}

uint32_t bytes_to_u32_ct(const uint8_t b[4])
{
    return ((uint32_t)b[0] << 24) |
           ((uint32_t)b[1] << 16) |
           ((uint32_t)b[2] << 8) |
           ((uint32_t)b[3]);
}

void overapproximation(char secret, char public)
{

    char data[4] = {};

    data[0] = secret;
    data[1] = 1;
    data[2] = secret;
    data[3] = 1;

    unsigned char result1 = 0;
    unsigned char result2 = 0;
    unsigned char result3 = 0;

    char i = 0;
    while (i < 4)
    {
        result2 += data[i];
        if (i % 2 == 1)
            result1 += data[i];
        i++;
    }

    result3 = data[2];

    char arr[256] = {};
    char a;
    if (public == 'x')
        a = arr[result1];
    else if (public == 'y')
        a = arr[result2];
    else if (public == 'z')
        a = arr[result3];

    char result4 = 0;
    if (public == 'x')
    {
        result4 = secret;
    }
    a = arr[result4];
}
