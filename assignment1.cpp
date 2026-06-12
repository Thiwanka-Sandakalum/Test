#include <string>
#include <cassert>
#include <utility>

struct AlnumTable
{
    bool table[256];
    constexpr AlnumTable() : table{}
    {
        for (int c = 0; c < 256; ++c)
            table[c] = (c >= '0' && c <= '9') ||
                       (c >= 'A' && c <= 'Z') ||
                       (c >= 'a' && c <= 'z');
    }
};
static constexpr AlnumTable kAlnum{};

inline bool is_word_char(unsigned char c)
{
    return kAlnum.table[c];
}

std::string reverse_words(std::string str)
{
    const size_t n = str.size();
    size_t i = 0;

    while (i < n)
    {
        if (!is_word_char(static_cast<unsigned char>(str[i])))
        {
            ++i;
            continue;
        }

        size_t j = i;
        while (j < n && is_word_char(static_cast<unsigned char>(str[j])))
            ++j;

        // In-place two-pointer swap over just this word's range.
        size_t l = i, r = j - 1;
        while (l < r)
        {
            std::swap(str[l], str[r]);
            ++l;
            --r;
        }

        i = j;
    }

    return str;
}

int main()
{
    std::string test_str = "String; 2be reversed...";
    assert(reverse_words(test_str) == "gnirtS; eb2 desrever...");

    return 0;
}
