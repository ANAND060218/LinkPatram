from engine import fusion_weight


def test_adaptive_weight_for_indic_scripts():
    for question in ('हिंदी प्रश्न', 'বাংলা প্রশ্ন', 'தமிழ் கேள்வி',
                     'తెలుగు ప్రశ్న', 'ಕನ್ನಡ ಪ್ರಶ್ನೆ', 'മലയാളം ചോദ്യം',
                     'ગુજરાતી પ્રશ્ન', 'ਪੰਜਾਬੀ ਸਵਾਲ', 'ଓଡ଼ିଆ ପ୍ରଶ୍ନ', 'اردو سوال'):
        assert fusion_weight(question) == .2
    assert fusion_weight('Budget 2026') == .75
    assert fusion_weight('Budget annexure') == .5
