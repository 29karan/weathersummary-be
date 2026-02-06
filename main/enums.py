from django.db.models.enums import IntegerChoices


class SeasonChoices(IntegerChoices):
    SPRING = 1, 'Spring'
    SUMMER = 2, 'Summer'
    AUTUMN = 3, 'Autumn'
    WINTER = 4, 'Winter'
    
class MonthChoices(IntegerChoices):
    JANUARY = 1, 'January'
    FEBRUARY = 2, 'February'
    MARCH = 3, 'March'
    APRIL = 4, 'April'
    MAY = 5, 'May'
    JUNE = 6, 'June'
    JULY = 7, 'July'
    AUGUST = 8, 'August'
    SEPTEMBER = 9, 'September'
    OCTOBER = 10, 'October'
    NOVEMBER = 11, 'November'
    DECEMBER = 12, 'December'