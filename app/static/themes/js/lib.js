/**
 * Created by usman on 03/06/15.
 */

function empty(e) {
    switch(e) {
        case "":
        case undefined:
        case 0:
        case "0":
        case null:
        case false:
        case typeof this == "undefined":
            return true;
        default:
            return false;
    }
}

function getparam(sParam){
    var sPageURL = window.location.search.substring(1);
    var sURLVariables = sPageURL.split('&');
    for (var i = 0; i < sURLVariables.length; i++){
        var sParameterName = sURLVariables[i].split('=');
        if (sParameterName[0] == sParam){
            var str = sParameterName[1];
            str = str.replace(/\+/g, ' ');
            str = decodeURIComponent(str);
            return str;
        }
    }
}

function ajaxindicatorstart(text) {
    if(jQuery('body').find('#resultLoading').attr('id') != 'resultLoading'){
    jQuery('body').append('<div id="resultLoading" style="display:none"><div><img src="/static/themes/images/ajax-loader.gif"><div>'+text+'</div></div><div class="bg"></div></div>');
    }

    jQuery('#resultLoading').css({
        'width':'100%',
        'height':'100%',
        'position':'fixed',
        'z-index':'10000000',
        'top':'0',
        'left':'0',
        'right':'0',
        'bottom':'0',
        'margin':'auto'
    });

    jQuery('#resultLoading .bg').css({
        'background':'#000000',
        'opacity':'0.7',
        'width':'100%',
        'height':'100%',
        'position':'absolute',
        'top':'0'
    });

    jQuery('#resultLoading>div:first').css({
        'width': '250px',
        'height':'75px',
        'text-align': 'center',
        'position': 'fixed',
        'top':'0',
        'left':'0',
        'right':'0',
        'bottom':'0',
        'margin':'auto',
        'font-size':'16px',
        'z-index':'10',
        'color':'#ffffff'

    });

    jQuery('#resultLoading .bg').height('100%');
    jQuery('#resultLoading').fadeIn(300);
    jQuery('body').css('cursor', 'wait');
}

function ajaxindicatorstop() {
    jQuery('#resultLoading .bg').height('100%');
    jQuery('#resultLoading').fadeOut(300);
    jQuery('body').css('cursor', 'default');
}

var constants = {
    MESSAGE_SERVER_PROBLEM : "There is problem on server, please contact our administrator.",
    MESSAGE_SERVICE_ACCESS_NOT_ALLOWED : "You're not allowed to access this service.",
    MESSAGE_EMAIL_OR_PASS_NOT_VALID : "Your email address or password not valid.",
    MESSAGE_USERNAME_MUST_BE_FILLED : "Username must be filled",
    MESSAGE_USERNAME_LESS_THAN : "Username Must Be At Least 6 Characters",
    MESSAGE_USERNAME_GREATER_THAN : "Username cannot more than 100 characters",
    MESSAGE_USERNAME_ALREADY_EXISTS : "Your username already register",
    MESSAGE_EMAIL_MUST_BE_FILLED : "Email must be filled",
    MESSAGE_EMAIL_NOT_VALID : "Email not valid",
    MESSAGE_EMAIL_GREATER_THAN : "Email cannot more than 100 characters",
    MESSAGE_ADDRESS_MUST_BE_FILLED : "Address must be filled",
    MESSAGE_PASSWORD_MUST_BE_FILLED : "Password must be filled",
    MESSAGE_PASSWORD_LESS_THAN : "Password Must Be At Least 8 Characters",
    MESSAGE_PASSWORD_GREATER_THAN : "Your Password cannot more than 20 characters",
    MESSAGE_CONFIRM_PASSWORD_MUST_BE_FILLED : "Confirm Password must be filled",
    MESSAGE_CONFIRM_PASSWORD_LESS_THAN : "Confirm Password Must Be At Least 6 Characters",
    MESSAGE_PASS_CONFIRM_NOT_SIMILAR : "Confirm Password not same",
    MESSAGE_LEVEL_USER_MUST_BE_SELECTED : "Level User must be selected",
    MESSAGE_YOU_NOT_AUTHORIZE : "You\'re not authorize",
    MESSAGE_COMMENT_MUST_BE_FILLED : "Comment must be filled",
};